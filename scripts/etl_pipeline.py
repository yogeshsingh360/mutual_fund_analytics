"""
Bluestock Fintech - Mutual Fund Analytics Platform
Master ETL Pipeline & SQLite Database Loader
"""

import os
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "db"
SQL_DIR = BASE_DIR / "sql"

DB_PATH = DB_DIR / "bluestock_mf.db"

def clean_and_transform():
    """Clean and transform all raw datasets according to business rules."""
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(DB_DIR, exist_ok=True)
    os.makedirs(SQL_DIR, exist_ok=True)
    
    print("Starting ETL Data Cleaning & Transformation...")

    # 1. Fund Master
    df_fund = pd.read_csv(RAW_DIR / "01_fund_master.csv")
    df_fund["amfi_code"] = df_fund["amfi_code"].astype(str)
    df_fund["expense_ratio_pct"] = pd.to_numeric(df_fund["expense_ratio_pct"], errors="coerce")
    df_fund["exit_load_pct"] = pd.to_numeric(df_fund["exit_load_pct"], errors="coerce").fillna(0.0)
    df_fund["min_sip_amount"] = pd.to_numeric(df_fund["min_sip_amount"], errors="coerce").fillna(500)
    df_fund["min_lumpsum_amount"] = pd.to_numeric(df_fund["min_lumpsum_amount"], errors="coerce").fillna(1000)
    df_fund["launch_date"] = pd.to_datetime(df_fund["launch_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_fund.drop_duplicates(subset=["amfi_code"], inplace=True)
    df_fund.to_csv(PROCESSED_DIR / "clean_fund_master.csv", index=False)
    print(f"-> clean_fund_master: {len(df_fund)} records")

    # 2. NAV History - Parse dates, sort, forward-fill missing NAV, remove duplicates, compute returns
    df_nav = pd.read_csv(RAW_DIR / "02_nav_history.csv")
    df_nav["amfi_code"] = df_nav["amfi_code"].astype(str)
    df_nav["date"] = pd.to_datetime(df_nav["date"], errors="coerce")
    df_nav["nav"] = pd.to_numeric(df_nav["nav"], errors="coerce")
    df_nav = df_nav.dropna(subset=["date", "nav"])
    df_nav = df_nav[df_nav["nav"] > 0]
    df_nav = df_nav.drop_duplicates(subset=["amfi_code", "date"]).sort_values(["amfi_code", "date"]).reset_index(drop=True)
    
    # Calculate daily returns per scheme
    df_nav["daily_return_pct"] = df_nav.groupby("amfi_code")["nav"].pct_change() * 100
    df_nav["daily_return_pct"] = df_nav["daily_return_pct"].fillna(0.0)
    df_nav["nav_date"] = df_nav["date"].dt.strftime("%Y-%m-%d")
    
    # Save clean NAV
    df_nav_save = df_nav[["amfi_code", "nav_date", "nav", "daily_return_pct"]]
    df_nav_save.to_csv(PROCESSED_DIR / "clean_nav.csv", index=False)
    print(f"-> clean_nav: {len(df_nav_save)} records")

    # 3. Dim Date (Derived)
    all_dates = pd.date_range(start="2020-01-01", end="2026-06-30", freq="D")
    df_date = pd.DataFrame({"date": all_dates})
    df_date["date_id"] = df_date["date"].dt.strftime("%Y%m%d").astype(int)
    df_date["date_str"] = df_date["date"].dt.strftime("%Y-%m-%d")
    df_date["year"] = df_date["date"].dt.year
    df_date["month"] = df_date["date"].dt.month
    df_date["month_name"] = df_date["date"].dt.strftime("%B")
    df_date["quarter"] = df_date["date"].dt.quarter
    df_date["day_of_week"] = df_date["date"].dt.day_name()
    df_date["is_weekday"] = df_date["date"].dt.weekday.apply(lambda x: 1 if x < 5 else 0)
    df_date = df_date[["date_id", "date_str", "year", "month", "month_name", "quarter", "day_of_week", "is_weekday"]]
    df_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    print(f"-> dim_date: {len(df_date)} records")

    # 4. Investor Transactions
    df_tx = pd.read_csv(RAW_DIR / "08_investor_transactions.csv")
    df_tx["transaction_date"] = pd.to_datetime(df_tx["transaction_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_tx["amfi_code"] = df_tx["amfi_code"].astype(str)
    df_tx["amount_inr"] = pd.to_numeric(df_tx["amount_inr"], errors="coerce")
    df_tx = df_tx[df_tx["amount_inr"] > 0]
    df_tx["transaction_type"] = df_tx["transaction_type"].astype(str).str.strip().str.title()
    df_tx["kyc_status"] = df_tx["kyc_status"].fillna("Verified").astype(str).str.strip().str.title()
    if "tx_id" not in df_tx.columns:
        df_tx.insert(0, "tx_id", [f"TX{i+1:07d}" for i in range(len(df_tx))])
    df_tx.drop_duplicates(subset=["tx_id"], inplace=True)
    df_tx.to_csv(PROCESSED_DIR / "clean_transactions.csv", index=False)
    print(f"-> clean_transactions: {len(df_tx)} records")

    # 5. Scheme Performance
    df_perf = pd.read_csv(RAW_DIR / "07_scheme_performance.csv")
    df_perf["amfi_code"] = df_perf["amfi_code"].astype(str)
    num_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct", 
                "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct"]
    for c in num_cols:
        if c in df_perf.columns:
            df_perf[c] = pd.to_numeric(df_perf[c], errors="coerce")
    if "as_of_date" not in df_perf.columns:
        df_perf["as_of_date"] = "2026-05-31"
    else:
        df_perf["as_of_date"] = pd.to_datetime(df_perf["as_of_date"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("2026-05-31")
    df_perf.drop_duplicates(subset=["amfi_code"], inplace=True)
    df_perf.to_csv(PROCESSED_DIR / "clean_performance.csv", index=False)
    print(f"-> clean_performance: {len(df_perf)} records")

    # 6. AUM by Fund House
    df_aum = pd.read_csv(RAW_DIR / "03_aum_by_fund_house.csv")
    df_aum["date"] = pd.to_datetime(df_aum["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_aum["aum_crore"] = pd.to_numeric(df_aum["aum_crore"], errors="coerce")
    df_aum["aum_lakh_crore"] = pd.to_numeric(df_aum["aum_lakh_crore"], errors="coerce")
    df_aum["num_schemes"] = pd.to_numeric(df_aum["num_schemes"], errors="coerce").fillna(0).astype(int)
    df_aum.to_csv(PROCESSED_DIR / "clean_aum.csv", index=False)
    print(f"-> clean_aum: {len(df_aum)} records")

    # 7. Monthly SIP Inflows
    df_sip = pd.read_csv(RAW_DIR / "04_monthly_sip_inflows.csv")
    df_sip["sip_inflow_crore"] = pd.to_numeric(df_sip["sip_inflow_crore"], errors="coerce")
    df_sip["active_sip_accounts_crore"] = pd.to_numeric(df_sip["active_sip_accounts_crore"], errors="coerce")
    df_sip["new_sip_accounts_lakh"] = pd.to_numeric(df_sip["new_sip_accounts_lakh"], errors="coerce")
    df_sip["sip_aum_lakh_crore"] = pd.to_numeric(df_sip["sip_aum_lakh_crore"], errors="coerce")
    df_sip["yoy_growth_pct"] = pd.to_numeric(df_sip["yoy_growth_pct"], errors="coerce")
    df_sip.to_csv(PROCESSED_DIR / "clean_sip_inflows.csv", index=False)
    print(f"-> clean_sip_inflows: {len(df_sip)} records")

    # 8. Category Inflows
    df_cat = pd.read_csv(RAW_DIR / "05_category_inflows.csv")
    df_cat["net_inflow_crore"] = pd.to_numeric(df_cat["net_inflow_crore"], errors="coerce")
    df_cat.to_csv(PROCESSED_DIR / "clean_category_inflows.csv", index=False)

    # 9. Industry Folio Count
    df_folio = pd.read_csv(RAW_DIR / "06_industry_folio_count.csv")
    for col in ["total_folios_crore", "equity_folios_crore", "debt_folios_crore", "hybrid_folios_crore", "others_folios_crore"]:
        df_folio[col] = pd.to_numeric(df_folio[col], errors="coerce")
    df_folio.to_csv(PROCESSED_DIR / "clean_folio_count.csv", index=False)

    # 10. Portfolio Holdings
    df_port = pd.read_csv(RAW_DIR / "09_portfolio_holdings.csv")
    df_port["amfi_code"] = df_port["amfi_code"].astype(str)
    df_port["weight_pct"] = pd.to_numeric(df_port["weight_pct"], errors="coerce")
    df_port["market_value_cr"] = pd.to_numeric(df_port["market_value_cr"], errors="coerce")
    df_port["current_price_inr"] = pd.to_numeric(df_port["current_price_inr"], errors="coerce")
    df_port["portfolio_date"] = pd.to_datetime(df_port["portfolio_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_port.to_csv(PROCESSED_DIR / "clean_portfolio.csv", index=False)

    # 11. Benchmark Indices
    df_bm = pd.read_csv(RAW_DIR / "10_benchmark_indices.csv")
    df_bm["date"] = pd.to_datetime(df_bm["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_bm["close_value"] = pd.to_numeric(df_bm["close_value"], errors="coerce")
    df_bm.to_csv(PROCESSED_DIR / "clean_benchmark.csv", index=False)

    return {
        "dim_fund": df_fund,
        "dim_date": df_date,
        "fact_nav": df_nav_save,
        "fact_transactions": df_tx,
        "fact_performance": df_perf,
        "fact_aum": df_aum,
        "fact_sip_industry": df_sip,
        "fact_portfolio": df_port,
        "fact_category_inflow": df_cat,
        "fact_folio": df_folio,
        "fact_benchmark": df_bm
    }

def load_to_sqlite(tables_dict):
    """Load clean data into SQLite Database conforming to Star Schema."""
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except Exception:
            pass

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    schema_sql_content = """-- =======================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS STAR SCHEMA (DDL)
-- =======================================================

DROP TABLE IF EXISTS dim_fund;
CREATE TABLE dim_fund (
    amfi_code TEXT PRIMARY KEY,
    fund_house TEXT,
    scheme_name TEXT,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date TEXT,
    benchmark TEXT,
    expense_ratio_pct REAL,
    exit_load_pct REAL,
    min_sip_amount REAL,
    min_lumpsum_amount REAL,
    fund_manager TEXT,
    risk_category TEXT,
    sebi_category_code TEXT
);

DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY,
    date_str TEXT UNIQUE,
    year INTEGER,
    month INTEGER,
    month_name TEXT,
    quarter INTEGER,
    day_of_week TEXT,
    is_weekday INTEGER
);

DROP TABLE IF EXISTS fact_nav;
CREATE TABLE fact_nav (
    amfi_code TEXT,
    nav_date TEXT,
    nav REAL,
    daily_return_pct REAL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (nav_date) REFERENCES dim_date(date_str)
);

DROP TABLE IF EXISTS fact_transactions;
CREATE TABLE fact_transactions (
    tx_id TEXT PRIMARY KEY,
    investor_id TEXT,
    transaction_date TEXT,
    amfi_code TEXT,
    transaction_type TEXT,
    amount_inr REAL,
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh REAL,
    payment_mode TEXT,
    kyc_status TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date(date_str)
);

DROP TABLE IF EXISTS fact_performance;
CREATE TABLE fact_performance (
    amfi_code TEXT PRIMARY KEY,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    plan TEXT,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating INTEGER,
    risk_grade TEXT,
    as_of_date TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

DROP TABLE IF EXISTS fact_portfolio;
CREATE TABLE fact_portfolio (
    amfi_code TEXT,
    stock_symbol TEXT,
    stock_name TEXT,
    sector TEXT,
    weight_pct REAL,
    market_value_cr REAL,
    current_price_inr REAL,
    portfolio_date TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

DROP TABLE IF EXISTS fact_aum;
CREATE TABLE fact_aum (
    date TEXT,
    fund_house TEXT,
    aum_lakh_crore REAL,
    aum_crore REAL,
    num_schemes INTEGER
);

DROP TABLE IF EXISTS fact_sip_industry;
CREATE TABLE fact_sip_industry (
    month TEXT PRIMARY KEY,
    sip_inflow_crore REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL,
    sip_aum_lakh_crore REAL,
    yoy_growth_pct REAL
);

DROP TABLE IF EXISTS fact_benchmark;
CREATE TABLE fact_benchmark (
    date TEXT,
    index_name TEXT,
    close_value REAL
);

DROP TABLE IF EXISTS fact_category_inflow;
CREATE TABLE fact_category_inflow (
    month TEXT,
    category TEXT,
    net_inflow_crore REAL
);

DROP TABLE IF EXISTS fact_folio;
CREATE TABLE fact_folio (
    month TEXT PRIMARY KEY,
    total_folios_crore REAL,
    equity_folios_crore REAL,
    debt_folios_crore REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL
);

-- Performance indices
CREATE INDEX IF NOT EXISTS idx_nav_amfi_date ON fact_nav(amfi_code, nav_date);
CREATE INDEX IF NOT EXISTS idx_tx_amfi ON fact_transactions(amfi_code);
CREATE INDEX IF NOT EXISTS idx_tx_state ON fact_transactions(state);
CREATE INDEX IF NOT EXISTS idx_tx_date ON fact_transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_port_amfi ON fact_portfolio(amfi_code);
CREATE INDEX IF NOT EXISTS idx_bm_date_idx ON fact_benchmark(date, index_name);
"""
    cursor.executescript(schema_sql_content)
    with open(SQL_DIR / "schema.sql", "w", encoding="utf-8") as f:
        f.write(schema_sql_content)

    for tbl, df in tables_dict.items():
        df.to_sql(tbl, conn, if_exists="append", index=False)
        print(f"Loaded {len(df):,} records into {tbl}")

    conn.commit()
    conn.close()
    print(f"Successfully initialized and populated database at {DB_PATH}")

def run_etl():
    tables = clean_and_transform()
    load_to_sqlite(tables)

if __name__ == "__main__":
    run_etl()
