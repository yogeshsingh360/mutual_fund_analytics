-- =======================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS - 10 ANALYTICAL SQL QUERIES
-- =======================================================

-- Query 1: Top 5 Funds by AUM
SELECT 
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    p.aum_crore,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- Query 2: Monthly Average NAV for Top Large Cap Funds (2025)
SELECT 
    strftime('%Y-%m', nav_date) AS year_month,
    f.scheme_name,
    ROUND(AVG(nav), 2) AS avg_monthly_nav,
    ROUND(MIN(nav), 2) AS min_monthly_nav,
    ROUND(MAX(nav), 2) AS max_monthly_nav
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
WHERE f.sub_category = 'Large Cap' AND nav_date LIKE '2025%'
GROUP BY year_month, f.scheme_name
ORDER BY year_month ASC, avg_monthly_nav DESC;

-- Query 3: Monthly SIP Inflow YoY Growth Analysis
SELECT 
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM fact_sip_industry
WHERE yoy_growth_pct IS NOT NULL
ORDER BY month DESC;

-- Query 4: Investor Transaction Distribution by State
SELECT 
    state,
    COUNT(tx_id) AS total_transactions,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_cr,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_size_inr,
    ROUND(COUNT(CASE WHEN transaction_type = 'SIP' THEN 1 END) * 100.0 / COUNT(tx_id), 2) AS sip_share_pct
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_cr DESC;

-- Query 5: Low Expense Ratio Funds (Expense Ratio < 1.0%)
SELECT 
    amfi_code,
    scheme_name,
    fund_house,
    category,
    plan,
    expense_ratio_pct,
    risk_category
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- Query 6: Top 5 Fund Houses by Total AUM (Latest Quarter Dec 2025)
SELECT 
    fund_house,
    aum_crore,
    aum_lakh_crore,
    num_schemes,
    date
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC
LIMIT 5;

-- Query 7: Top 5 Schemes by 3-Year CAGR & Alpha
SELECT 
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    p.alpha,
    p.sharpe_ratio,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 5;

-- Query 8: T30 vs B30 Geographic & Demographic Breakdown
SELECT 
    city_tier,
    COUNT(DISTINCT investor_id) AS unique_investors,
    COUNT(tx_id) AS transaction_count,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_volume_cr,
    ROUND(AVG(amount_inr), 2) AS avg_transaction_inr,
    ROUND(AVG(annual_income_lakh), 2) AS avg_investor_income_lakh
FROM fact_transactions
GROUP BY city_tier;

-- Query 9: High-Performance Star Funds (Sharpe > 0.8 & Positive Alpha)
SELECT 
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.alpha,
    p.beta,
    p.max_drawdown_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.sharpe_ratio > 0.8 AND p.alpha > 0
ORDER BY p.sharpe_ratio DESC;

-- Query 10: Sector Concentration Across All Equity Portfolios
SELECT 
    sector,
    COUNT(DISTINCT amfi_code) AS funds_invested_count,
    ROUND(AVG(weight_pct), 2) AS avg_portfolio_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_exposure_cr
FROM fact_portfolio
GROUP BY sector
ORDER BY total_exposure_cr DESC;
