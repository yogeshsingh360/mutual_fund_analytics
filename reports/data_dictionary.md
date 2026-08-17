# Bluestock Fintech - Data Dictionary & Schema Documentation

## Database Overview
- **Database Engine**: SQLite 3 (production-ready star schema)
- **Database File**: `db/bluestock_mf.db`
- **Total Tables**: 8 core tables (2 Dimension tables, 6 Fact tables)

---

## 1. Dimension Tables

### `dim_fund`
Master metadata for 40 mutual fund schemes across major AMCs in India.
- **Primary Key**: `amfi_code` (TEXT)

| Column Name | Data Type | Description | Constraints / Examples |
|-------------|-----------|-------------|------------------------|
| `amfi_code` | TEXT (PK) | AMFI unique identifier code | e.g., '125497', '119551' |
| `fund_house` | TEXT | Asset Management Company (AMC) name | SBI Mutual Fund, HDFC Mutual Fund |
| `scheme_name` | TEXT | Full name of the mutual fund scheme | HDFC Top 100 Fund - Direct Plan - Growth |
| `category` | TEXT | Asset Class Category | Equity, Debt, Hybrid |
| `sub_category` | TEXT | SEBI Fund Categorization | Large Cap, Mid Cap, Small Cap, Gilt |
| `plan` | TEXT | Investment Plan Type | Direct, Regular |
| `launch_date` | TEXT | Scheme inception date | Format: YYYY-MM-DD |
| `benchmark` | TEXT | Underlying benchmark index | NIFTY 100 TRI, NIFTY Midcap 150 TRI |
| `expense_ratio_pct` | REAL | Total Expense Ratio (TER) in % | Range: 0.10% to 2.50% |
| `exit_load_pct` | REAL | Exit load penalty percentage | e.g., 1.0% |
| `min_sip_amount` | REAL | Minimum allowable monthly SIP | e.g., 500 INR |
| `min_lumpsum_amount` | REAL | Minimum allowable lump-sum investment | e.g., 1000 INR |
| `fund_manager` | TEXT | Primary fund manager name | Sohini Andani, Rahul Baijal |
| `risk_category` | TEXT | SEBI Riskometer Grade | Low, Moderate, High, Very High |
| `sebi_category_code` | TEXT | Internal standardized categorization | EC01 (Large), EC02 (Mid), EC03 (Small) |

---

### `dim_date`
Calendar dimension covering dates from 2020 through 2026.
- **Primary Key**: `date_id` (INTEGER)

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `date_id` | INTEGER (PK) | Date integer surrogate key (YYYYMMDD) |
| `date_str` | TEXT (Unique)| Date string in YYYY-MM-DD format |
| `year` | INTEGER | Calendar Year (2020 - 2026) |
| `month` | INTEGER | Month number (1 - 12) |
| `month_name` | TEXT | Full month name (e.g. January) |
| `quarter` | INTEGER | Financial Quarter (1, 2, 3, 4) |
| `day_of_week` | TEXT | Day name (Monday - Sunday) |
| `is_weekday` | INTEGER | 1 for Monday–Friday, 0 for Weekend |

---

## 2. Fact Tables

### `fact_nav`
Daily Net Asset Value records for all 40 tracked mutual fund schemes.
- **Composite Key / Index**: `(amfi_code, nav_date)`

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `amfi_code` | TEXT (FK) | Reference to `dim_fund.amfi_code` |
| `nav_date` | TEXT (FK) | Reference to `dim_date.date_str` |
| `nav` | REAL | Net Asset Value in INR (anchored to real AMFI data) |
| `daily_return_pct` | REAL | Daily percentage change in NAV: `(NAV_t / NAV_{t-1} - 1) * 100` |

---

### `fact_transactions`
Transaction logs for 5,000 retail and HNI investors across 12 Indian states.
- **Primary Key**: `tx_id` (TEXT)

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `tx_id` | TEXT (PK) | Unique Transaction ID (`TX0000001`...) |
| `investor_id` | TEXT | Unique Investor ID (`INV000001` to `INV005000`) |
| `transaction_date`| TEXT (FK) | Date of transaction |
| `amfi_code` | TEXT (FK) | Reference to `dim_fund.amfi_code` |
| `transaction_type`| TEXT | Transaction nature: `SIP`, `Lumpsum`, `Redemption` |
| `amount_inr` | REAL | Transaction value in INR |
| `state` | TEXT | Investor domicile state |
| `city` | TEXT | Investor city |
| `city_tier` | TEXT | `T30` (Top 30 cities) vs `B30` (Beyond Top 30) |
| `age_group` | TEXT | Investor age bracket: `18-25`, `26-35`, `36-45`, `46-55`, `56+` |
| `gender` | TEXT | `Male` / `Female` |
| `annual_income_lakh` | REAL | Annual income in Rs. Lakh |
| `payment_mode` | TEXT | `UPI`, `Net Banking`, `Mandate`, `Cheque` |
| `kyc_status` | TEXT | `Verified` (92%), `Pending` (8%) |

---

### `fact_performance`
Calculated fund performance and risk-adjusted statistics.
- **Primary Key**: `amfi_code` (TEXT)

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `amfi_code` | TEXT (PK, FK) | Reference to `dim_fund.amfi_code` |
| `scheme_name` | TEXT | Full scheme name |
| `fund_house` | TEXT | AMC name |
| `category` | TEXT | Asset category |
| `plan` | TEXT | Direct vs Regular |
| `return_1yr_pct` | REAL | 1-Year absolute return (%) |
| `return_3yr_pct` | REAL | 3-Year CAGR (%) |
| `return_5yr_pct` | REAL | 5-Year CAGR (%) |
| `benchmark_3yr_pct`| REAL | Benchmark Index 3-Year CAGR (%) |
| `alpha` | REAL | Excess return over benchmark: $R_p - R_m$ |
| `beta` | REAL | Sensitivity to market movements ($\beta$) |
| `sharpe_ratio` | REAL | Annualized Sharpe ratio: $\frac{R_p - R_f}{\sigma_p}$ with $R_f = 6.5\%$ |
| `sortino_ratio` | REAL | Annualized Sortino ratio penalizing downside volatility |
| `std_dev_ann_pct` | REAL | Annualized return volatility $\sigma_{ann}$ |
| `max_drawdown_pct`| REAL | Worst peak-to-trough drop (%) |
| `aum_crore` | REAL | Scheme AUM in Rs. Crore |
| `expense_ratio_pct`| REAL | Total Expense Ratio (%) |
| `morningstar_rating`| INTEGER | Performance Star rating (1 to 5 Stars) |
| `risk_grade` | TEXT | SEBI Risk Rating |
| `as_of_date` | TEXT | As of calculation date |

---

### `fact_portfolio`
Portfolio equity holdings and sector allocations.

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `amfi_code` | TEXT (FK) | Reference to `dim_fund.amfi_code` |
| `stock_symbol` | TEXT | NSE/BSE ticker symbol |
| `stock_name` | TEXT | Company full name |
| `sector` | TEXT | Industry sector (Banking, IT, Auto, etc.) |
| `weight_pct` | REAL | Portfolio allocation percentage (%) |
| `market_value_cr` | REAL | Market holding value in Rs. Crore |
| `current_price_inr` | REAL | Underlying stock price |
| `portfolio_date` | TEXT | Portfolio disclosure date |

---

### `fact_aum`
Quarterly AUM trends of the top 10 Indian fund houses (2022 - 2025).

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `date` | TEXT | Quarter end date |
| `fund_house` | TEXT | AMC name |
| `aum_crore` | REAL | Assets Under Management (Rs. Crore) |
| `aum_lakh_crore` | REAL | Assets Under Management (Rs. Lakh Crore) |
| `num_schemes` | INTEGER | Active schemes count |

---

### `fact_sip_industry`
Macro industry monthly SIP statistics published by AMFI India.

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `month` | TEXT (PK) | Period (YYYY-MM) |
| `sip_inflow_crore` | REAL | Monthly SIP gross inflow (Rs. Crore) |
| `active_sip_accounts_crore` | REAL | Total active SIP accounts (Crore) |
| `new_sip_accounts_lakh` | REAL | Monthly new SIP registrations (Lakh) |
| `sip_aum_lakh_crore` | REAL | Total Industry SIP AUM (Rs. Lakh Crore) |
| `yoy_growth_pct` | REAL | Year-over-Year SIP growth (%) |
