# Bluestock Mutual Fund Analytics Platform

An end-to-end mutual fund analytics and interactive dashboard student project built with Python, Pandas, SQLite, and Streamlit.

---

## Overview

The Bluestock Mutual Fund Analytics Platform processes raw mutual fund price histories, fund master details, and investor transaction logs into a clean relational database, allowing users to explore fund returns, historical Net Asset Value (NAV) trends, category distributions, and investor demographics through an interactive web interface.

---

## Features

- **Data Processing Pipeline:** Reads raw CSV files, forward-fills missing daily NAV values, cleans metadata, and builds a 4-table SQLite database (`db/bluestock_mf.db`).
- **Financial Analytics:** Computes 1-Year, 3-Year, and 5-Year CAGR returns, annual volatility, Sharpe ratios, expense ratios, and total AUM.
- **Interactive Web Dashboard:** Built with Streamlit and Plotly, featuring 4 tabs:
  1. Market Overview: Total AUM, fund counts, category summaries, and pie charts.
  2. Fund Performance: Individual fund NAV price history line charts and comparison master table.
  3. Investor Transactions: State-wise investment breakdown and transaction type shares.
  4. Fund Search: Filter funds by category, minimum return, and maximum expense ratio.
- **Jupyter Notebook Analysis:** Step-by-step notebook (`mutual_fund_analysis.ipynb`) for interactive data exploration.

---

## Prerequisites

- Python 3.8 or higher
- `pip` package manager

---

## Installation & Setup

### 1. Clone or Download the Project

Navigate to the project directory:
```bash
cd bluestock_mf_capstone
```

### 2. Install Required Packages

Install all dependencies listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

Main packages used:
- `pandas` - Data manipulation
- `numpy` - Numerical operations
- `streamlit` - Web application framework
- `plotly` - Interactive charting
- `matplotlib` & `seaborn` - Plotting in Jupyter notebook

---

## Running the Project

### Step 1: Run the Data Pipeline

Execute the pipeline script to clean data and generate the SQLite database:
```bash
python run_pipeline.py
```

Output files generated:
- SQLite Database: `db/bluestock_mf.db`
- Processed CSV files: `data/processed/`

### Step 2: Launch the Web Dashboard

Start the Streamlit app:
```bash
python app.py
```
Or run directly using Streamlit:
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501` to view the dashboard.

### Step 3: Open the Jupyter Notebook (Optional)

To explore the data interactively in Jupyter:
```bash
jupyter notebook mutual_fund_analysis.ipynb
```

---

## Database Schema

The SQLite database (`db/bluestock_mf.db`) contains 4 clean tables:

1. **`funds`**
   - `amfi_code`: Unique scheme ID
   - `scheme_name`: Name of the fund
   - `fund_house`: Asset Management Company (AMC)
   - `category`: Asset class (Equity, Debt, etc.)
   - `category_name`: Specific category (Large Cap, Mid Cap, Small Cap, etc.)
   - `plan`: Regular or Direct
   - `expense_ratio_pct`: Annual management fee percentage
   - `return_1yr_pct`: 1-Year CAGR return %
   - `return_3yr_pct`: 3-Year CAGR return %
   - `return_5yr_pct`: 5-Year CAGR return %
   - `sharpe_ratio`: Risk-adjusted return measure
   - `aum_crore`: Total Assets Under Management in Rupees Crore

2. **`nav_history`**
   - `amfi_code`: Scheme ID
   - `scheme_name`: Name of the fund
   - `nav_date`: Record date (YYYY-MM-DD)
   - `nav`: Net Asset Value in INR

3. **`investor_transactions`**
   - `tx_id`: Unique transaction ID
   - `investor_id`: Unique investor ID
   - `transaction_date`: Date of investment
   - `amfi_code`: Scheme ID
   - `transaction_type`: SIP, Lumpsum, or Redemption
   - `amount_inr`: Investment amount in INR
   - `city`: Investor city
   - `state`: Investor state
   - `city_tier`: T30 (Top 30 metros) or B30 (Tier 2/3 cities)

4. **`category_summary`**
   - `category`: Category name
   - `total_funds`: Number of funds in category
   - `avg_1yr_return_pct`: Average 1Y return
   - `avg_3yr_return_pct`: Average 3Y return
   - `avg_expense_ratio_pct`: Average expense ratio
   - `total_aum_crore`: Combined AUM in Rupees Crore

---

## Project Directory Structure

```text
bluestock_mf_capstone/
├── app.py                      # Streamlit dashboard application
├── run_pipeline.py             # Pipeline orchestrator script
├── clean_data.py               # Data cleaning and database creation logic
├── mutual_fund_analysis.ipynb  # Interactive data analysis notebook
├── requirements.txt            # Python dependencies
├── README.md                   # End-to-end documentation
├── db/
│   └── bluestock_mf.db         # SQLite database file
├── data/
│   ├── raw/                    # Raw input datasets
│   └── processed/              # Cleaned CSV exports
└── sql/
    ├── schema.sql              # Database DDL table schema
    └── queries.sql             # Sample SQL queries
```

---

## Financial Terms Glossary

- **NAV (Net Asset Value):** The price per unit of a mutual fund scheme on a specific date.
- **AUM (Assets Under Management):** The total monetary value of assets managed by a mutual fund scheme or fund house.
- **SIP (Systematic Investment Plan):** An investment route allowing investors to contribute fixed amounts periodically.
- **CAGR (Compounded Annual Growth Rate):** The annualized rate of return earned over an investment horizon longer than one year.
- **Sharpe Ratio:** Calculated as `(Fund Return - Risk Free Rate) / Standard Deviation`. A higher Sharpe ratio indicates better return generated per unit of risk.
- **Expense Ratio:** The percentage of fund assets used for administrative, management, and operational costs.
- **T30 vs B30:** Classification used in Indian financial markets representing Top 30 Metro Cities (T30) versus Beyond 30 Smaller Cities (B30).
