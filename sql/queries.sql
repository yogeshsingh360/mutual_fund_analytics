-- =======================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS - BEGINNER & INTERMEDIATE SQL QUERIES
-- =======================================================

-- Query 1: Top 5 Funds by AUM (Assets Under Management)
SELECT 
    amfi_code,
    scheme_name,
    fund_house,
    category_name AS category,
    aum_crore,
    return_3yr_pct,
    sharpe_ratio
FROM funds
ORDER BY aum_crore DESC
LIMIT 5;

-- Query 2: Category Summary Performance
SELECT 
    category,
    total_funds,
    avg_3yr_return_pct,
    avg_expense_ratio_pct,
    total_aum_crore
FROM category_summary
ORDER BY total_aum_crore DESC;

-- Query 3: Funds with Low Expense Ratio (< 1.0%)
SELECT 
    amfi_code,
    scheme_name,
    fund_house,
    category_name AS category,
    plan,
    expense_ratio_pct
FROM funds
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- Query 4: Monthly Average NAV for SBI Bluechip Fund
SELECT 
    strftime('%Y-%m', nav_date) AS year_month,
    scheme_name,
    ROUND(AVG(nav), 2) AS avg_nav,
    ROUND(MIN(nav), 2) AS min_nav,
    ROUND(MAX(nav), 2) AS max_nav
FROM nav_history
WHERE amfi_code = 119551
GROUP BY year_month, scheme_name
ORDER BY year_month ASC;

-- Query 5: Investor Transaction Volume by State
SELECT 
    state,
    COUNT(tx_id) AS total_transactions,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_cr,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_size
FROM investor_transactions
GROUP BY state
ORDER BY total_amount_cr DESC;

-- Query 6: T30 (Tier 1 Metro) vs B30 (Tier 2/3 Cities) Volume Comparison
SELECT 
    city_tier,
    COUNT(tx_id) AS total_transactions,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_cr,
    ROUND(AVG(amount_inr), 2) AS avg_transaction_amount
FROM investor_transactions
GROUP BY city_tier;

-- Query 7: Top 5 Funds by 3-Year CAGR (Compounded Annual Growth Rate)
SELECT 
    amfi_code,
    scheme_name,
    fund_house,
    category_name AS category,
    return_3yr_pct,
    sharpe_ratio,
    risk_grade
FROM funds
ORDER BY return_3yr_pct DESC
LIMIT 5;
