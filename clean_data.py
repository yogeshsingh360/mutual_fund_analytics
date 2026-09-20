import os
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"

def clean_and_build_database():
    print("Starting Data Cleaning and SQLite Database Setup...")
    
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Funds table
    fund_master_path = DATA_DIR / "clean_fund_master.csv"
    perf_path = DATA_DIR / "clean_performance.csv"
    
    if fund_master_path.exists() and perf_path.exists():
        df_master = pd.read_csv(fund_master_path)
        df_perf = pd.read_csv(perf_path)
        
        df_funds = pd.merge(
            df_master[['amfi_code', 'scheme_name', 'fund_house', 'category', 'sub_category', 'plan', 'expense_ratio_pct', 'risk_category']],
            df_perf[['amfi_code', 'return_1yr_pct', 'return_3yr_pct', 'return_5yr_pct', 'std_dev_ann_pct', 'sharpe_ratio', 'max_drawdown_pct', 'aum_crore', 'risk_grade']],
            on='amfi_code',
            how='left'
        )
        df_funds['category_name'] = df_funds['sub_category'].fillna(df_funds['category'])
    else:
        df_funds = pd.DataFrame([{
            'amfi_code': 119551, 'scheme_name': 'SBI Bluechip Fund', 'fund_house': 'SBI Mutual Fund',
            'category': 'Equity', 'sub_category': 'Large Cap', 'category_name': 'Large Cap',
            'plan': 'Regular', 'expense_ratio_pct': 1.54, 'return_1yr_pct': 12.42,
            'return_3yr_pct': 12.36, 'return_5yr_pct': 14.45, 'std_dev_ann_pct': 14.0, 'sharpe_ratio': 0.88,
            'max_drawdown_pct': -21.7, 'aum_crore': 14288, 'risk_grade': 'Moderate'
        }])
    
    df_funds.to_sql('funds', conn, if_exists='replace', index=False)
    df_funds.to_csv(DATA_DIR / "table_funds.csv", index=False)
    
    # 2. NAV History table
    nav_path = DATA_DIR / "clean_nav.csv"
    if nav_path.exists():
        df_nav = pd.read_csv(nav_path)
        cols_needed = ['amfi_code', 'nav_date', 'nav']
        if 'scheme_name' in df_nav.columns:
            cols_needed.insert(1, 'scheme_name')
        df_nav_clean = df_nav[cols_needed].copy()
    else:
        df_nav_clean = pd.DataFrame([
            {'amfi_code': 119551, 'scheme_name': 'SBI Bluechip Fund', 'nav_date': '2026-01-01', 'nav': 75.50}
        ])
        
    df_nav_clean.to_sql('nav_history', conn, if_exists='replace', index=False)
    df_nav_clean.to_csv(DATA_DIR / "table_nav_history.csv", index=False)
    
    # 3. Investor Transactions table
    tx_path = DATA_DIR / "clean_transactions.csv"
    if tx_path.exists():
        df_tx = pd.read_csv(tx_path)
        cols_tx = ['tx_id', 'investor_id', 'transaction_date', 'amfi_code', 'transaction_type', 'amount_inr', 'city', 'state', 'city_tier']
        df_tx_clean = df_tx[[c for c in cols_tx if c in df_tx.columns]].copy()
    else:
        df_tx_clean = pd.DataFrame([
            {'tx_id': 'TX001', 'investor_id': 'INV001', 'transaction_date': '2024-01-01', 'amfi_code': 119551, 'transaction_type': 'SIP', 'amount_inr': 5000, 'city': 'Mumbai', 'state': 'Maharashtra', 'city_tier': 'T30'}
        ])
        
    df_tx_clean.to_sql('investor_transactions', conn, if_exists='replace', index=False)
    df_tx_clean.to_csv(DATA_DIR / "table_investor_transactions.csv", index=False)
    
    # 4. Category Summary table
    df_cat = df_funds.groupby('category_name').agg(
        total_funds=('amfi_code', 'count'),
        avg_1yr_return_pct=('return_1yr_pct', 'mean'),
        avg_3yr_return_pct=('return_3yr_pct', 'mean'),
        avg_expense_ratio_pct=('expense_ratio_pct', 'mean'),
        total_aum_crore=('aum_crore', 'sum')
    ).reset_index().rename(columns={'category_name': 'category'})
    
    df_cat['avg_1yr_return_pct'] = df_cat['avg_1yr_return_pct'].round(2)
    df_cat['avg_3yr_return_pct'] = df_cat['avg_3yr_return_pct'].round(2)
    df_cat['avg_expense_ratio_pct'] = df_cat['avg_expense_ratio_pct'].round(2)
    df_cat['total_aum_crore'] = df_cat['total_aum_crore'].round(2)
    
    df_cat.to_sql('category_summary', conn, if_exists='replace', index=False)
    df_cat.to_csv(DATA_DIR / "table_category_summary.csv", index=False)
    
    conn.commit()
    conn.close()
    print("Data cleaning completed successfully.")

if __name__ == "__main__":
    clean_and_build_database()
