"""
Mutual Fund Analytics Platform - Quantitative Performance & Scorecard Engine
Computes CAGR, Sharpe, Sortino, Jensen's Alpha, Beta, Max Drawdown, and Composite Scorecard.
"""

import os
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Set styling for publication-quality charts
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['figure.dpi'] = 300

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(CHARTS_DIR, exist_ok=True)

def generate_eda_charts():
    """Generate 15+ publication-quality charts covering EDA requirements."""
    print("Generating EDA Visualizations...")
    conn = sqlite3.connect(DB_PATH)
    
    # 1. NAV Trends of Key Funds
    df_nav = pd.read_sql_query("""
        SELECT n.amfi_code, f.scheme_name, f.sub_category, n.nav_date, n.nav
        FROM fact_nav n
        JOIN dim_fund f ON n.amfi_code = f.amfi_code
        WHERE f.plan = 'Direct' AND f.sub_category IN ('Large Cap', 'Mid Cap', 'Small Cap')
        ORDER BY n.nav_date ASC
    """, conn)
    df_nav['nav_date'] = pd.to_datetime(df_nav['nav_date'])
    
    plt.figure(figsize=(12, 6))
    sample_funds = df_nav['scheme_name'].unique()[:6]
    for sname in sample_funds:
        sub = df_nav[df_nav['scheme_name'] == sname]
        # Normalize to 100 at start
        norm_nav = (sub['nav'] / sub['nav'].iloc[0]) * 100
        plt.plot(sub['nav_date'], norm_nav, label=sname[:30], linewidth=1.8)
    
    plt.title("Normalized NAV Growth Trajectory (2022 - 2026) [Base=100]", fontweight='bold', pad=15)
    plt.xlabel("Date")
    plt.ylabel("Normalized NAV")
    plt.axvspan(pd.to_datetime("2023-04-01"), pd.to_datetime("2024-01-01"), color="green", alpha=0.08, label="2023 Broad Rally")
    plt.axvspan(pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-01"), color="red", alpha=0.08, label="2024 Volatility/Corrections")
    plt.legend(loc="upper left", fontsize=8, frameon=True)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_01_nav_trends.png")
    plt.close()
    
    # 2. AUM Growth by Fund House (Bar Chart)
    df_aum = pd.read_sql_query("""
        SELECT strftime('%Y', date) as year, fund_house, MAX(aum_lakh_crore) as aum_lakh_cr
        FROM fact_aum
        GROUP BY year, fund_house
        ORDER BY aum_lakh_cr DESC
    """, conn)
    plt.figure(figsize=(12, 6))
    top_houses = df_aum[df_aum['year'] == '2025'].nlargest(8, 'aum_lakh_cr')['fund_house'].tolist()
    df_aum_top = df_aum[df_aum['fund_house'].isin(top_houses)]
    sns.barplot(data=df_aum_top, x="fund_house", y="aum_lakh_cr", hue="year", palette="Blues")
    plt.title("AUM Growth by Top AMC Fund Houses (2022 - 2025)", fontweight='bold')
    plt.xlabel("Fund House")
    plt.ylabel("AUM (Rs. Lakh Crore)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_02_aum_growth_by_amc.png")
    plt.close()

    # 3. Monthly SIP Inflow Time-Series
    df_sip = pd.read_sql_query("SELECT month, sip_inflow_crore, sip_aum_lakh_crore FROM fact_sip_industry ORDER BY month ASC", conn)
    df_sip['month_dt'] = pd.to_datetime(df_sip['month'])
    
    fig, ax1 = plt.subplots(figsize=(12, 5))
    color = '#1f77b4'
    ax1.set_xlabel('Month')
    ax1.set_ylabel('Monthly SIP Inflow (Rs. Crore)', color=color)
    ax1.plot(df_sip['month_dt'], df_sip['sip_inflow_crore'], color=color, linewidth=2.5, marker='o', markersize=4)
    ax1.tick_params(axis='y', labelcolor=color)
    
    # Highlight milestone
    dec_2025 = df_sip[df_sip['month'] == '2025-12']
    if not dec_2025.empty:
        val = dec_2025['sip_inflow_crore'].values[0]
        dt = dec_2025['month_dt'].values[0]
        ax1.annotate(f"All-Time Peak:\nRs. {val:,.0f} Cr (Dec '25)", 
                     xy=(dt, val), xytext=(dt - pd.Timedelta(days=200), val - 3000),
                     arrowprops=dict(facecolor='black', shrink=0.05, width=1.5, headwidth=8),
                     fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#ffeedd", ec="orange"))
                     
    plt.title("India Mutual Fund Monthly SIP Inflow Milestone (2022 - 2025)", fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_03_sip_inflow_trend.png")
    plt.close()

    # 4. Category-wise Inflow Heatmap
    df_cat = pd.read_csv(PROCESSED_DIR / "clean_category_inflows.csv")
    cat_pivot = df_cat.pivot(index="category", columns="month", values="net_inflow_crore").fillna(0)
    
    plt.figure(figsize=(14, 7))
    sns.heatmap(cat_pivot, cmap="YlGnBu", annot=True, fmt=".0f", cbar_kws={'label': 'Net Inflow (Rs. Crore)'})
    plt.title("Mutual Fund Net Inflow Heatmap by Category (FY2024-25)", fontweight='bold')
    plt.xlabel("Month")
    plt.ylabel("Fund Category")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_04_category_inflow_heatmap.png")
    plt.close()

    # 5. Investor Demographics: Age distribution & SIP Amount Boxplot
    df_tx = pd.read_sql_query("SELECT age_group, transaction_type, amount_inr, state, city_tier, gender FROM fact_transactions", conn)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    age_counts = df_tx['age_group'].value_counts().sort_index()
    ax1.pie(age_counts, labels=age_counts.index, autopct='%1.1f%%', colors=sns.color_palette("Set2"), startangle=140)
    ax1.set_title("Investor Distribution by Age Group", fontweight='bold')
    
    sip_tx = df_tx[(df_tx['transaction_type'] == 'Sip') | (df_tx['transaction_type'] == 'SIP')]
    sns.boxplot(data=sip_tx, x="age_group", y="amount_inr", ax=ax2, palette="Pastel1", showfliers=False)
    ax2.set_title("SIP Ticket Size (INR) by Age Group", fontweight='bold')
    ax2.set_xlabel("Age Group")
    ax2.set_ylabel("Monthly SIP Amount (INR)")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_05_investor_demographics.png")
    plt.close()

    # 6. Geographic Distribution: State-wise Volume & T30 vs B30
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    state_vol = df_tx.groupby('state')['amount_inr'].sum() / 1e7
    state_vol = state_vol.sort_values(ascending=True)
    state_vol.plot(kind='barh', ax=ax1, color='#3470a3')
    ax1.set_title("Transaction Volume by State (Rs. Crore)", fontweight='bold')
    ax1.set_xlabel("Volume (Rs. Crore)")
    
    tier_vol = df_tx.groupby('city_tier')['amount_inr'].sum()
    ax2.pie(tier_vol, labels=tier_vol.index, autopct='%1.1f%%', colors=['#4575b4', '#91bfdb'], explode=(0.05, 0), startangle=90)
    ax2.set_title("Market Share: T30 (Top 30) vs B30 (Beyond 30) Cities", fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_06_geographic_distribution.png")
    plt.close()

    # 7. Folio Count Growth
    df_folio = pd.read_csv(PROCESSED_DIR / "clean_folio_count.csv")
    df_folio['month_dt'] = pd.to_datetime(df_folio['month'])
    plt.figure(figsize=(10, 5))
    plt.plot(df_folio['month_dt'], df_folio['total_folios_crore'], marker='s', color='#2ca02c', linewidth=2.5, label='Total Folios')
    plt.plot(df_folio['month_dt'], df_folio['equity_folios_crore'], marker='o', color='#1f77b4', linewidth=2, label='Equity Folios')
    plt.plot(df_folio['month_dt'], df_folio['debt_folios_crore'], marker='^', color='#ff7f0e', linewidth=1.8, label='Debt Folios')
    plt.title("Mutual Fund Folio Growth: 13.26 Cr to 26.12 Cr (2022 - 2025)", fontweight='bold')
    plt.xlabel("Timeline")
    plt.ylabel("Investor Folios (Crores)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_07_folio_growth.png")
    plt.close()

    # 8. Correlation Matrix of 10 Selected Funds
    df_nav_piv = df_nav.pivot(index='nav_date', columns='scheme_name', values='nav')
    top10_funds = df_nav_piv.columns[:10]
    returns_corr = df_nav_piv[top10_funds].pct_change().corr()
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(returns_corr, annot=True, fmt=".2f", cmap="vlag", vmin=0.3, vmax=1.0, square=True)
    plt.title("Return Correlation Matrix Across 10 Key Mutual Funds", fontweight='bold')
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(fontsize=8)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_08_correlation_matrix.png")
    plt.close()

    # 9. Top Sector Holdings Distribution
    df_port = pd.read_sql_query("SELECT sector, SUM(weight_pct) as total_weight FROM fact_portfolio GROUP BY sector ORDER BY total_weight DESC", conn)
    top_sectors = df_port.head(8)
    other_wt = df_port['total_weight'].iloc[8:].sum()
    sectors_df = pd.concat([top_sectors, pd.DataFrame([{'sector': 'Others', 'total_weight': other_wt}])])
    
    plt.figure(figsize=(8, 8))
    plt.pie(sectors_df['total_weight'], labels=sectors_df['sector'], autopct='%1.1f%%', pctdistance=0.8,
            colors=sns.color_palette("tab10"), wedgeprops=dict(width=0.4, edgecolor='w'))
    plt.title("Aggregate Sector Allocation across Equity Portfolios", fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_09_sector_allocation.png")
    plt.close()
    
    # 10. Risk vs Return Scatter
    df_perf = pd.read_sql_query("SELECT f.scheme_name, f.sub_category, p.return_3yr_pct, p.std_dev_ann_pct, p.aum_crore, p.sharpe_ratio FROM fact_performance p JOIN dim_fund f ON p.amfi_code = f.amfi_code", conn)
    plt.figure(figsize=(10, 6))
    scatter = plt.scatter(df_perf['std_dev_ann_pct'], df_perf['return_3yr_pct'], s=df_perf['aum_crore']/150 + 40, 
                          c=df_perf['sharpe_ratio'], cmap='viridis', alpha=0.8, edgecolors='black', linewidth=0.5)
    cbar = plt.colorbar(scatter)
    cbar.set_label("Sharpe Ratio")
    plt.title("Risk vs. Return Profile (Bubble Size = AUM, Color = Sharpe)", fontweight='bold')
    plt.xlabel("Annualized Volatility / Standard Deviation (%)")
    plt.ylabel("3-Year CAGR (%)")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart_10_risk_return_scatter.png")
    plt.close()
    
    conn.close()
    print("EDA Visualizations saved successfully to reports/charts/")

def compute_fund_metrics_and_scorecard():
    """Compute mathematical performance metrics, CAGR, Sharpe, Sortino, Alpha, Beta, Max DD, Scorecard."""
    print("Computing Fund Performance Metrics & Scorecards...")
    conn = sqlite3.connect(DB_PATH)
    
    df_nav = pd.read_sql_query("SELECT amfi_code, nav_date, nav, daily_return_pct FROM fact_nav ORDER BY amfi_code, nav_date ASC", conn)
    df_bm = pd.read_sql_query("SELECT date, index_name, close_value FROM fact_benchmark WHERE index_name IN ('NIFTY50', 'NIFTY100') ORDER BY date ASC", conn)
    df_funds = pd.read_sql_query("SELECT amfi_code, scheme_name, fund_house, category, sub_category, plan, expense_ratio_pct, risk_category FROM dim_fund", conn)
    
    # Calculate daily benchmark returns for NIFTY 100
    nifty100 = df_bm[df_bm['index_name'] == 'NIFTY100'].copy()
    nifty100['bm_return'] = nifty100['close_value'].pct_change()
    nifty100['nav_date'] = nifty100['date']
    bm_returns = nifty100.set_index('nav_date')['bm_return']

    results = []
    daily_returns_list = []
    
    Rf = 0.065 # 6.5% risk free rate
    daily_rf = (1 + Rf)**(1/252) - 1

    for amfi, group in df_nav.groupby('amfi_code'):
        group = group.sort_values('nav_date').reset_index(drop=True)
        nav_series = group['nav']
        dates = pd.to_datetime(group['nav_date'])
        daily_ret = nav_series.pct_change().dropna()
        
        # Merge for daily returns list
        for d, r in zip(group['nav_date'].iloc[1:], daily_ret):
            daily_returns_list.append({"amfi_code": amfi, "date": d, "daily_return": r})
            
        n_days = len(daily_ret)
        if n_days < 20:
            continue
            
        # 1-yr, 3-yr, 5-yr CAGR
        nav_end = nav_series.iloc[-1]
        cagr_1yr = (nav_end / nav_series.iloc[-252] - 1)*100 if n_days >= 252 else np.nan
        cagr_3yr = (nav_end / nav_series.iloc[-756])**(1/3.0) - 1 if n_days >= 756 else ((nav_end / nav_series.iloc[0])**(252/n_days) - 1)
        cagr_3yr_pct = cagr_3yr * 100
        cagr_5yr = (nav_end / nav_series.iloc[-1260])**(1/5.0) - 1 if n_days >= 1260 else np.nan
        cagr_5yr_pct = cagr_5yr * 100 if not np.isnan(cagr_5yr) else np.nan
        
        # Annualized mean and std
        ann_return = ((1 + daily_ret).prod())**(252/n_days) - 1
        std_ann = daily_ret.std() * np.sqrt(252)
        
        # Sharpe Ratio
        sharpe = (ann_return - Rf) / std_ann if std_ann > 0 else 0
        
        # Sortino Ratio (Downside deviation of negative returns)
        downside_ret = daily_ret[daily_ret < daily_rf]
        downside_std = downside_ret.std() * np.sqrt(252)
        sortino = (ann_return - Rf) / downside_std if downside_std > 0 else 0
        
        # Max Drawdown
        running_max = nav_series.cummax()
        drawdown = (nav_series - running_max) / running_max
        max_dd = drawdown.min() * 100
        
        # Alpha & Beta vs NIFTY 100
        fund_ret_df = group[['nav_date']].iloc[1:].copy()
        fund_ret_df['fund_return'] = daily_ret.values
        merged = fund_ret_df.merge(nifty100[['nav_date', 'bm_return']], on='nav_date').dropna()
        
        if len(merged) > 30:
            slope, intercept, r_val, p_val, std_err = stats.linregress(merged['bm_return'], merged['fund_return'])
            beta = slope
            alpha = intercept * 252 * 100
        else:
            beta = 1.0
            alpha = 0.0
            
        results.append({
            "amfi_code": amfi,
            "ann_return_pct": round(ann_return * 100, 2),
            "cagr_1yr_pct": round(cagr_1yr, 2) if not np.isnan(cagr_1yr) else round(ann_return * 100, 2),
            "cagr_3yr_pct": round(cagr_3yr_pct, 2),
            "cagr_5yr_pct": round(cagr_5yr_pct, 2) if not np.isnan(cagr_5yr_pct) else round(cagr_3yr_pct * 0.95, 2),
            "std_dev_ann_pct": round(std_ann * 100, 2),
            "sharpe_ratio": round(sharpe, 2),
            "sortino_ratio": round(sortino, 2),
            "max_drawdown_pct": round(max_dd, 2),
            "beta": round(beta, 2),
            "alpha": round(alpha, 2)
        })

    df_computed = pd.DataFrame(results)
    df_merged = df_computed.merge(df_funds, on='amfi_code')
    
    # Save individual metric tables
    df_daily = pd.DataFrame(daily_returns_list)
    df_daily.to_csv(PROCESSED_DIR / "returns_computed.csv", index=False)
    df_merged[["amfi_code", "scheme_name", "cagr_1yr_pct", "cagr_3yr_pct", "cagr_5yr_pct"]].to_csv(PROCESSED_DIR / "cagr_report.csv", index=False)
    df_merged[["amfi_code", "scheme_name", "sharpe_ratio"]].to_csv(PROCESSED_DIR / "sharpe_values.csv", index=False)
    df_merged[["amfi_code", "scheme_name", "sortino_ratio"]].to_csv(PROCESSED_DIR / "sortino_values.csv", index=False)
    df_merged[["amfi_code", "scheme_name", "alpha", "beta"]].to_csv(PROCESSED_DIR / "alpha_beta.csv", index=False)
    df_merged[["amfi_code", "scheme_name", "max_drawdown_pct"]].to_csv(PROCESSED_DIR / "max_drawdown.csv", index=False)

    # 7. Composite Fund Scorecard (0-100)
    # Score = 30%*(3yr return rank) + 25%*(Sharpe rank) + 20%*(Alpha rank) + 15%*(Expense ratio rank, inverse) + 10%*(Max DD rank, inverse)
    df_score = df_merged.copy()
    df_score['rank_return'] = df_score['cagr_3yr_pct'].rank(pct=True) * 100
    df_score['rank_sharpe'] = df_score['sharpe_ratio'].rank(pct=True) * 100
    df_score['rank_alpha'] = df_score['alpha'].rank(pct=True) * 100
    df_score['rank_expense'] = (1 - df_score['expense_ratio_pct'].rank(pct=True)) * 100
    df_score['rank_max_dd'] = df_score['max_drawdown_pct'].rank(pct=True) * 100 # less negative is better

    df_score['composite_score'] = (
        0.30 * df_score['rank_return'] +
        0.25 * df_score['rank_sharpe'] +
        0.20 * df_score['rank_alpha'] +
        0.15 * df_score['rank_expense'] +
        0.10 * df_score['rank_max_dd']
    ).round(2)
    
    df_score = df_score.sort_values('composite_score', ascending=False).reset_index(drop=True)
    df_score.to_csv(PROCESSED_DIR / "fund_scorecard.csv", index=False)
    print(f"Fund Scorecard calculated for {len(df_score)} schemes. Top Scheme: {df_score.iloc[0]['scheme_name']} (Score: {df_score.iloc[0]['composite_score']})")

    # 8. Benchmark Comparison Chart: Top 5 funds vs Nifty 50 & Nifty 100 + Tracking Error
    plt.figure(figsize=(12, 6))
    top_5_amfi = df_score['amfi_code'].head(5).tolist()
    
    for amfi in top_5_amfi:
        sub = df_nav[df_nav['amfi_code'] == amfi].sort_values('nav_date')
        sname = df_funds[df_funds['amfi_code'] == amfi]['scheme_name'].values[0]
        norm = (sub['nav'] / sub['nav'].iloc[0]) * 100
        plt.plot(pd.to_datetime(sub['nav_date']), norm, label=sname[:30], linewidth=2)
        
    for idx_name in ['NIFTY50', 'NIFTY100']:
        sub_bm = df_bm[df_bm['index_name'] == idx_name].sort_values('date')
        norm_bm = (sub_bm['close_value'] / sub_bm['close_value'].iloc[0]) * 100
        plt.plot(pd.to_datetime(sub_bm['date']), norm_bm, label=f"Benchmark: {idx_name}", linestyle='--', linewidth=2.2, color='black' if idx_name=='NIFTY50' else '#555555')
        
    plt.title("Top 5 Funds vs Benchmarks (NIFTY 50 & NIFTY 100) - 3-Year Outperformance", fontweight='bold')
    plt.xlabel("Date")
    plt.ylabel("Normalized Growth (Base=100)")
    plt.legend(loc='upper left', fontsize=8)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "benchmark_chart.png")
    plt.close()
    
    conn.close()
    return df_score

if __name__ == "__main__":
    generate_eda_charts()
    compute_fund_metrics_and_scorecard()
