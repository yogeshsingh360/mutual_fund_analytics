"""
Generate all 5 structured Jupyter notebooks for Bluestock Capstone Project.
"""

from pathlib import Path
import nbformat as nbf

BASE_DIR = Path(__file__).resolve().parent.parent
NB_DIR = BASE_DIR / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)

# 1. 01_data_ingestion.ipynb
nb1 = nbf.v4.new_notebook()
nb1.cells = [
    nbf.v4.new_markdown_cell("# Bluestock Fintech - Day 1: Data Ingestion & API Exploration\nThis notebook demonstrates automated ingestion of 10 mutual fund datasets and live NAV fetching via mfapi.in."),
    nbf.v4.new_code_cell("""import pandas as pd
import requests
from pathlib import Path
import glob

RAW_DIR = Path('../data/raw')
csv_files = sorted(glob.glob(str(RAW_DIR / '*.csv')))
print(f'Found {len(csv_files)} raw CSV datasets:')
for f in csv_files:
    df = pd.read_csv(f)
    print(f' - {Path(f).name}: {df.shape[0]:,} rows, {df.shape[1]} columns')
"""),
    nbf.v4.new_markdown_cell("## Live API Ingestion Demonstration (mfapi.in)"),
    nbf.v4.new_code_cell("""# Fetch sample live data for HDFC Top 100 (AMFI: 125497)
res = requests.get('https://api.mfapi.in/mf/125497')
data = res.json()
print('Fund Name:', data['meta']['scheme_name'])
print('Latest NAV Records Sample:', data['data'][:5])
"""),
    nbf.v4.new_markdown_cell("## AMFI Code Alignment & Integrity Check"),
    nbf.v4.new_code_cell("""df_master = pd.read_csv(RAW_DIR / '01_fund_master.csv')
df_nav = pd.read_csv(RAW_DIR / '02_nav_history.csv')

master_codes = set(df_master['amfi_code'].astype(str))
nav_codes = set(df_nav['amfi_code'].astype(str))
print('Total Schemes in Master:', len(master_codes))
print('Total Schemes in NAV History:', len(nav_codes))
print('Alignment:', master_codes == nav_codes)
""")
]
with open(NB_DIR / "01_data_ingestion.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb1, f)

# 2. 02_data_cleaning.ipynb
nb2 = nbf.v4.new_notebook()
nb2.cells = [
    nbf.v4.new_markdown_cell("# Bluestock Fintech - Day 2: Data Cleaning & SQL Database Design\nThis notebook covers data cleansing, missing value imputations, duplicate removals, and star schema creation."),
    nbf.v4.new_code_cell("""import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path('../db/bluestock_mf.db')
conn = sqlite3.connect(DB_PATH)

# Check all loaded tables
tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", conn)
print("Loaded SQLite Tables:")
print(tables)
"""),
    nbf.v4.new_markdown_cell("## Sample Analytical Queries Execution"),
    nbf.v4.new_code_cell("""# Query 1: Top 5 Funds by AUM
q1 = '''
SELECT f.amfi_code, f.scheme_name, f.fund_house, f.category, p.aum_crore, p.return_3yr_pct, p.sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;
'''
df_q1 = pd.read_sql_query(q1, conn)
df_q1
"""),
    nbf.v4.new_code_cell("""# Query 2: Low Expense Ratio Funds (< 1%)
q2 = '''
SELECT amfi_code, scheme_name, fund_house, category, plan, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC
LIMIT 10;
'''
pd.read_sql_query(q2, conn)
""")
]
with open(NB_DIR / "02_data_cleaning.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb2, f)

# 3. 03_eda_analysis.ipynb
nb3 = nbf.v4.new_notebook()
nb3.cells = [
    nbf.v4.new_markdown_cell("# Bluestock Fintech - Day 3: Exploratory Data Analysis (EDA)\nComprehensive analysis of NAV movements, AUM trends, SIP inflows, investor demographics, and sector exposures."),
    nbf.v4.new_code_cell("""import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
from pathlib import Path

DB_PATH = Path('../db/bluestock_mf.db')
conn = sqlite3.connect(DB_PATH)
"""),
    nbf.v4.new_markdown_cell("## 1. Industry AUM Growth (2022 - 2025)"),
    nbf.v4.new_code_cell("""df_aum = pd.read_sql_query("SELECT date, fund_house, aum_lakh_crore FROM fact_aum", conn)
df_aum_latest = df_aum[df_aum['date'] == df_aum['date'].max()].sort_values('aum_lakh_crore', ascending=False)
plt.figure(figsize=(10, 5))
sns.barplot(data=df_aum_latest.head(8), x='fund_house', y='aum_lakh_crore', palette='Blues_r')
plt.title('AUM by Top Fund Houses (Dec 2025)', fontweight='bold')
plt.xticks(rotation=30, ha='right')
plt.ylabel('AUM (Rs. Lakh Crore)')
plt.show()
"""),
    nbf.v4.new_markdown_cell("## 2. Monthly SIP Inflow Milestone"),
    nbf.v4.new_code_cell("""df_sip = pd.read_sql_query("SELECT month, sip_inflow_crore FROM fact_sip_industry ORDER BY month ASC", conn)
plt.figure(figsize=(10, 4))
plt.plot(df_sip['month'], df_sip['sip_inflow_crore'], color='#1f77b4', linewidth=2.5, marker='o')
plt.title('Monthly SIP Inflow Trajectory: Crossing Rs 31,000 Cr Milestone', fontweight='bold')
plt.xticks(rotation=90)
plt.ylabel('SIP Inflow (Rs. Crore)')
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()
"""),
    nbf.v4.new_markdown_cell("## 3. Investor Age Demographics and Ticket Sizes"),
    nbf.v4.new_code_cell("""df_tx = pd.read_sql_query("SELECT age_group, amount_inr, transaction_type FROM fact_transactions", conn)
sip_tx = df_tx[df_tx['transaction_type'].isin(['SIP', 'Sip'])]
plt.figure(figsize=(10, 4))
sns.boxplot(data=sip_tx, x='age_group', y='amount_inr', showfliers=False, palette='Set2')
plt.title('SIP Amount Distribution Across Age Groups', fontweight='bold')
plt.show()
""")
]
with open(NB_DIR / "03_eda_analysis.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb3, f)

# 4. 04_performance_analytics.ipynb
nb4 = nbf.v4.new_notebook()
nb4.cells = [
    nbf.v4.new_markdown_cell("# Bluestock Fintech - Day 4: Fund Performance Analytics & Scorecard\nCalculation of CAGR, Sharpe, Sortino, Alpha, Beta vs NIFTY 100, Maximum Drawdown, and Composite Scorecard."),
    nbf.v4.new_code_cell("""import pandas as pd
from pathlib import Path

PROCESSED_DIR = Path('../data/processed')
df_score = pd.read_csv(PROCESSED_DIR / 'fund_scorecard.csv')
print("Top 10 Mutual Funds Ranked by Composite Score (0 - 100):")
df_score[['amfi_code', 'scheme_name', 'sub_category', 'cagr_3yr_pct', 'sharpe_ratio', 'alpha', 'expense_ratio_pct', 'composite_score']].head(10)
"""),
    nbf.v4.new_markdown_cell("## Performance Metrics Distribution"),
    nbf.v4.new_code_cell("""import matplotlib.pyplot as plt
import seaborn as sns

fig, axes = plt.subplots(1, 3, figsize=(15, 4))
sns.histplot(df_score['cagr_3yr_pct'], kde=True, ax=axes[0], color='blue')
axes[0].set_title('3-Yr CAGR Distribution (%)')

sns.histplot(df_score['sharpe_ratio'], kde=True, ax=axes[1], color='green')
axes[1].set_title('Sharpe Ratio Distribution')

sns.histplot(df_score['alpha'], kde=True, ax=axes[2], color='purple')
axes[2].set_title('Alpha Distribution (%)')
plt.tight_layout()
plt.show()
""")
]
with open(NB_DIR / "04_performance_analytics.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb4, f)

# 5. 05_advanced_analytics.ipynb
nb5 = nbf.v4.new_notebook()
nb5.cells = [
    nbf.v4.new_markdown_cell("# Bluestock Fintech - Day 6: Advanced Analytics & Risk Modeling\nHistorical VaR/CVaR, Rolling Sharpe, Investor Cohort Analysis, SIP Attrition, and Sector Concentration (HHI)."),
    nbf.v4.new_code_cell("""import pandas as pd
from pathlib import Path

PROCESSED_DIR = Path('../data/processed')

# 1. Historical VaR & CVaR
df_var = pd.read_csv(PROCESSED_DIR / 'var_cvar_report.csv')
print("VaR / CVaR Summary (Lowest 95% 1-Day Risk):")
display(df_var.head(5))
"""),
    nbf.v4.new_markdown_cell("## 2. Investor Cohort Analysis"),
    nbf.v4.new_code_cell("""df_cohort = pd.read_csv(PROCESSED_DIR / 'cohort_analysis.csv')
df_cohort
"""),
    nbf.v4.new_markdown_cell("## 3. Sector Concentration (HHI Index)"),
    nbf.v4.new_code_cell("""df_hhi = pd.read_csv(PROCESSED_DIR / 'sector_hhi.csv')
df_hhi[['amfi_code', 'scheme_name', 'hhi_index', 'top_sector', 'top_sector_weight_pct', 'concentration_category']].head(8)
""")
]
with open(NB_DIR / "05_advanced_analytics.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb5, f)

print("All 5 Jupyter Notebooks created successfully in notebooks/ folder!")
