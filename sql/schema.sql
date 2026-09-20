-- =======================================================
-- Bluestock Mutual Fund Analytics - Simple 4-Table Schema (DDL)
-- =======================================================

-- 1. Mutual Funds Master & Metrics Table
DROP TABLE IF EXISTS funds;
CREATE TABLE funds (
    amfi_code INTEGER PRIMARY KEY,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    sub_category TEXT,
    category_name TEXT,
    plan TEXT,
    expense_ratio_pct REAL,
    risk_category TEXT,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    std_dev_ann_pct REAL,
    sharpe_ratio REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    risk_grade TEXT
);

-- 2. Daily NAV Price History
DROP TABLE IF EXISTS nav_history;
CREATE TABLE nav_history (
    nav_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code INTEGER,
    scheme_name TEXT,
    nav_date TEXT,
    nav REAL,
    FOREIGN KEY (amfi_code) REFERENCES funds(amfi_code)
);

-- 3. Investor Transactions & SIP Record
DROP TABLE IF EXISTS investor_transactions;
CREATE TABLE investor_transactions (
    tx_id TEXT PRIMARY KEY,
    investor_id TEXT,
    transaction_date TEXT,
    amfi_code INTEGER,
    transaction_type TEXT,
    amount_inr REAL,
    city TEXT,
    state TEXT,
    city_tier TEXT,
    FOREIGN KEY (amfi_code) REFERENCES funds(amfi_code)
);

-- 4. Category Summary Insights Table
DROP TABLE IF EXISTS category_summary;
CREATE TABLE category_summary (
    category TEXT PRIMARY KEY,
    total_funds INTEGER,
    avg_1yr_return_pct REAL,
    avg_3yr_return_pct REAL,
    avg_expense_ratio_pct REAL,
    total_aum_crore REAL
);
