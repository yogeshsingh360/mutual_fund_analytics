"""
Mutual Fund Analytics Platform - Advanced Risk & Portfolio Modeling
Calculates Value at Risk (VaR), CVaR, Rolling Sharpe, Investor Cohorts, and Portfolio HHI Concentration.
"""

import os
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['figure.dpi'] = 300

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"

def run_advanced_analytics():
    print("Running Advanced Analytics & Risk Modeling...")
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Historical VaR (95%) and CVaR (Expected Shortfall)
    df_nav = pd.read_sql_query("SELECT amfi_code, nav_date, nav, daily_return_pct FROM fact_nav ORDER BY amfi_code, nav_date ASC", conn)
    df_funds = pd.read_sql_query("SELECT amfi_code, scheme_name, sub_category, risk_category FROM dim_fund", conn)
    
    var_results = []
    for amfi, group in df_nav.groupby('amfi_code'):
        ret = group['daily_return_pct'].dropna()
        if len(ret) < 50:
            continue
        var_95 = np.percentile(ret, 5) # 5th percentile = 95% 1-day VaR
        cvar_95 = ret[ret <= var_95].mean()
        
        var_results.append({
            "amfi_code": amfi,
            "var_95_daily_pct": round(var_95, 3),
            "cvar_95_daily_pct": round(cvar_95, 3),
            "annualized_var_95_pct": round(var_95 * np.sqrt(252), 2),
            "annualized_cvar_95_pct": round(cvar_95 * np.sqrt(252), 2)
        })
        
    df_var = pd.DataFrame(var_results).merge(df_funds, on="amfi_code")
    df_var.sort_values("var_95_daily_pct", inplace=True)
    df_var.to_csv(PROCESSED_DIR / "var_cvar_report.csv", index=False)
    print(f"-> Historical VaR/CVaR computed for {len(df_var)} funds.")

    # 2. Rolling 90-day Sharpe Ratio for 5 Top Funds
    plt.figure(figsize=(12, 6))
    sample_funds = ['125497', '119551', '120503', '118632', '120841']
    
    for amfi in sample_funds:
        sub = df_nav[df_nav['amfi_code'] == amfi].sort_values('nav_date').copy()
        sub['daily_ret'] = sub['nav'].pct_change()
        # 90-day rolling Sharpe (annualized)
        rolling_mean = sub['daily_ret'].rolling(90).mean() * 252
        rolling_std = sub['daily_ret'].rolling(90).std() * np.sqrt(252)
        sub['rolling_sharpe'] = (rolling_mean - 0.065) / rolling_std
        
        sname = df_funds[df_funds['amfi_code'] == amfi]['scheme_name'].values[0]
        plt.plot(pd.to_datetime(sub['nav_date']), sub['rolling_sharpe'], label=sname[:28], linewidth=2)
        
    plt.axhline(0, color='red', linestyle=':', alpha=0.7, label='Zero Benchmark')
    plt.title("Rolling 90-Day Annualized Sharpe Ratio Comparison (2022 - 2026)", fontweight='bold')
    plt.xlabel("Timeline")
    plt.ylabel("Rolling Sharpe Ratio")
    plt.legend(loc="lower left", fontsize=8)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "rolling_sharpe_chart.png")
    plt.close()
    print("-> Rolling Sharpe chart saved.")

    # 3. Investor Cohort Analysis (Group by First Transaction Year)
    df_tx = pd.read_sql_query("SELECT investor_id, transaction_date, amfi_code, transaction_type, amount_inr, state, age_group, annual_income_lakh FROM fact_transactions", conn)
    df_tx['transaction_date'] = pd.to_datetime(df_tx['transaction_date'])
    df_tx['tx_year'] = df_tx['transaction_date'].dt.year
    
    # First tx date per investor
    first_tx = df_tx.groupby('investor_id')['transaction_date'].min().reset_index()
    first_tx['cohort_year'] = first_tx['transaction_date'].dt.year
    
    df_tx_cohort = df_tx.merge(first_tx[['investor_id', 'cohort_year']], on='investor_id')
    
    cohort_summary = df_tx_cohort.groupby('cohort_year').agg(
        total_investors=('investor_id', 'nunique'),
        total_transactions=('amount_inr', 'count'),
        total_invested_cr=('amount_inr', lambda x: round(x.sum() / 1e7, 2)),
        avg_transaction_inr=('amount_inr', lambda x: round(x.mean(), 2)),
        avg_sip_amount_inr=('amount_inr', lambda x: round(x[df_tx_cohort['transaction_type'].isin(['SIP', 'Sip'])].mean(), 2)),
        avg_investor_income_lakh=('annual_income_lakh', lambda x: round(x.mean(), 2))
    ).reset_index()
    
    cohort_summary.to_csv(PROCESSED_DIR / "cohort_analysis.csv", index=False)
    print("-> Cohort analysis completed.")

    # 4. SIP Continuation & Attrition Analysis (Gaps > 35 days)
    sip_tx = df_tx[df_tx['transaction_type'].isin(['SIP', 'Sip'])].sort_values(['investor_id', 'transaction_date'])
    sip_gaps = []
    
    for inv_id, group in sip_tx.groupby('investor_id'):
        if len(group) >= 4:
            gaps = group['transaction_date'].diff().dt.days.dropna()
            avg_gap = gaps.mean()
            max_gap = gaps.max()
            is_at_risk = 1 if max_gap > 35 else 0
            sip_gaps.append({
                "investor_id": inv_id,
                "total_sips": len(group),
                "avg_gap_days": round(avg_gap, 1),
                "max_gap_days": max_gap,
                "is_at_risk": is_at_risk,
                "status": "At-Risk (SIP Gap > 35d)" if is_at_risk else "Active & Consistent"
            })
            
    df_continuity = pd.DataFrame(sip_gaps)
    df_continuity.to_csv(PROCESSED_DIR / "sip_continuity.csv", index=False)
    at_risk_count = df_continuity['is_at_risk'].sum() if not df_continuity.empty else 0
    print(f"-> SIP Continuity evaluated for {len(df_continuity)} investors. At-Risk Investors: {at_risk_count}")

    # 5. Sector Concentration Analysis: Herfindahl-Hirschman Index (HHI)
    # HHI = sum(weight_pct ^ 2). (Normalized: HHI / 10000)
    df_port = pd.read_sql_query("SELECT amfi_code, sector, weight_pct FROM fact_portfolio", conn)
    hhi_results = []
    for amfi, group in df_port.groupby('amfi_code'):
        # Sum of squared weights
        hhi = (group['weight_pct'] ** 2).sum()
        hhi_results.append({
            "amfi_code": amfi,
            "hhi_index": round(hhi, 2),
            "top_sector": group.sort_values('weight_pct', ascending=False).iloc[0]['sector'],
            "top_sector_weight_pct": round(group.sort_values('weight_pct', ascending=False).iloc[0]['weight_pct'], 2),
            "concentration_category": "Highly Concentrated" if hhi > 2500 else ("Moderately Concentrated" if hhi > 1500 else "Well Diversified")
        })
        
    df_hhi = pd.DataFrame(hhi_results).merge(df_funds, on="amfi_code")
    df_hhi.sort_values("hhi_index", ascending=False, inplace=True)
    df_hhi.to_csv(PROCESSED_DIR / "sector_hhi.csv", index=False)
    
    # Plot HHI Bar Chart
    plt.figure(figsize=(12, 6))
    sns.barplot(data=df_hhi.head(10), x="hhi_index", y="scheme_name", hue="concentration_category", palette="magma")
    plt.title("Portfolio Sector Concentration (Top 10 HHI Scores)", fontweight='bold')
    plt.xlabel("Herfindahl-Hirschman Index (HHI)")
    plt.ylabel("Mutual Fund Scheme")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "sector_hhi_chart.png")
    plt.close()
    print("-> Sector HHI report and chart generated.")

    conn.close()

if __name__ == "__main__":
    run_advanced_analytics()
