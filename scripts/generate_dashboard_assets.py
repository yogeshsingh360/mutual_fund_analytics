"""
Generate 4 Dashboard Page PNG Screenshots and combined Dashboard.pdf
"""

from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DASH_DIR = BASE_DIR / "dashboard"
SCREENSHOTS_DIR = DASH_DIR / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
df_funds = pd.read_sql_query("SELECT * FROM dim_fund", conn)
df_nav = pd.read_sql_query("SELECT * FROM fact_nav", conn)
df_tx = pd.read_sql_query("SELECT * FROM fact_transactions", conn)
df_perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
df_aum = pd.read_sql_query("SELECT * FROM fact_aum", conn)
df_sip = pd.read_sql_query("SELECT * FROM fact_sip_industry", conn)
df_cat = pd.read_sql_query("SELECT * FROM fact_category_inflow", conn)
df_bm = pd.read_sql_query("SELECT * FROM fact_benchmark", conn)
conn.close()

# Page 1: Industry Overview
fig = plt.figure(figsize=(14, 8), dpi=200)
fig.patch.set_facecolor('#f8f9fa')
plt.suptitle("BLUESTOCK FINTECH - PAGE 1: INDUSTRY OVERVIEW", fontsize=16, fontweight='bold', y=0.98, color="#0d233a")

# KPI Cards row
kpis = [("TOTAL AUM", "Rs. 81.0 L Cr", "#1f77b4"), ("SIP INFLOW", "Rs. 31,002 Cr", "#2ca02c"), ("FOLIOS", "26.12 Cr", "#9467bd"), ("SCHEMES", "1,908", "#ff7f0e")]
for i, (title, val, col) in enumerate(kpis):
    ax = fig.add_axes([0.05 + i*0.23, 0.82, 0.20, 0.10])
    ax.set_facecolor('white')
    ax.text(0.1, 0.65, title, fontsize=9, fontweight='bold', color='gray')
    ax.text(0.1, 0.2, val, fontsize=14, fontweight='bold', color=col)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color('#dddddd')

ax1 = fig.add_axes([0.05, 0.1, 0.50, 0.65])
sns.barplot(data=df_aum[df_aum['date'] == df_aum['date'].max()].sort_values('aum_lakh_crore', ascending=False).head(8), 
            x='fund_house', y='aum_lakh_crore', ax=ax1, palette='Blues_r')
ax1.set_title("AUM by Top AMC Fund Houses (Dec 2025)", fontweight='bold')
ax1.set_xticklabels(ax1.get_xticklabels(), rotation=30, ha='right', fontsize=8)
ax1.set_ylabel("AUM (Rs. Lakh Crore)")

ax2 = fig.add_axes([0.62, 0.1, 0.33, 0.65])
top_aum = df_aum[df_aum['date'] == df_aum['date'].max()].sort_values('aum_lakh_crore', ascending=False).head(5)
ax2.pie(top_aum['aum_lakh_crore'], labels=top_aum['fund_house'], autopct='%1.1f%%', colors=sns.color_palette("Set2"), startangle=140)
ax2.set_title("Market Share of Top AMCs", fontweight='bold')

plt.savefig(SCREENSHOTS_DIR / "page1_industry_overview.png", bbox_inches='tight')
plt.close()

# Page 2: Fund Performance & Scorecard
fig = plt.figure(figsize=(14, 8), dpi=200)
fig.patch.set_facecolor('#f8f9fa')
plt.suptitle("BLUESTOCK FINTECH - PAGE 2: FUND PERFORMANCE & SCORECARD", fontsize=16, fontweight='bold', y=0.98, color="#0d233a")

ax1 = fig.add_axes([0.06, 0.48, 0.42, 0.42])
scatter = ax1.scatter(df_perf['std_dev_ann_pct'], df_perf['return_3yr_pct'], c=df_perf['sharpe_ratio'], cmap='viridis', s=df_perf['aum_crore']/120 + 30, alpha=0.85, edgecolors='black', linewidth=0.5)
plt.colorbar(scatter, ax=ax1, label="Sharpe Ratio")
ax1.set_title("Risk vs. Return Profile (Bubble=AUM, Color=Sharpe)", fontweight='bold', fontsize=10)
ax1.set_xlabel("Volatility / Std Dev (%)")
ax1.set_ylabel("3-Yr CAGR (%)")

ax2 = fig.add_axes([0.55, 0.48, 0.40, 0.42])
top_perf = df_perf.sort_values('return_3yr_pct', ascending=False).head(5)
ax2.barh(top_perf['scheme_name'].str[:25], top_perf['return_3yr_pct'], color='#2ca02c')
ax2.set_title("Top 5 Mutual Funds by 3-Yr CAGR (%)", fontweight='bold', fontsize=10)
ax2.set_xlabel("3-Yr CAGR (%)")

# Table on bottom
ax3 = fig.add_axes([0.06, 0.08, 0.88, 0.32])
ax3.axis('off')
scorecard_df = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv").head(6)
table_data = scorecard_df[['amfi_code', 'scheme_name', 'sub_category', 'cagr_3yr_pct', 'sharpe_ratio', 'alpha', 'expense_ratio_pct', 'composite_score']].values
cols = ['AMFI Code', 'Scheme Name', 'Category', '3-Yr Return %', 'Sharpe', 'Alpha %', 'TER %', 'Score (0-100)']
table = ax3.table(cellText=table_data, colLabels=cols, loc='center', cellLoc='center')
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.4)
for k, cell in table.get_celld().items():
    if k[0] == 0:
        cell.set_facecolor('#0d233a')
        cell.set_text_props(color='white', weight='bold')

plt.savefig(SCREENSHOTS_DIR / "page2_fund_performance.png", bbox_inches='tight')
plt.close()

# Page 3: Investor Analytics
fig = plt.figure(figsize=(14, 8), dpi=200)
fig.patch.set_facecolor('#f8f9fa')
plt.suptitle("BLUESTOCK FINTECH - PAGE 3: INVESTOR ANALYTICS & DEMOGRAPHICS", fontsize=16, fontweight='bold', y=0.98, color="#0d233a")

ax1 = fig.add_axes([0.06, 0.52, 0.42, 0.38])
state_vol = (df_tx.groupby('state')['amount_inr'].sum() / 1e7).sort_values(ascending=True)
state_vol.plot(kind='barh', ax=ax1, color='#1f77b4')
ax1.set_title("Investment Volume by State (Rs. Crore)", fontweight='bold', fontsize=10)

ax2 = fig.add_axes([0.55, 0.52, 0.40, 0.38])
type_vol = df_tx.groupby('transaction_type')['amount_inr'].sum()
ax2.pie(type_vol, labels=type_vol.index, autopct='%1.1f%%', colors=['#4575b4', '#74add1', '#f46d43'], startangle=140)
ax2.set_title("SIP vs Lumpsum vs Redemption Share", fontweight='bold', fontsize=10)

ax3 = fig.add_axes([0.06, 0.08, 0.42, 0.35])
sip_only = df_tx[df_tx['transaction_type'].isin(['SIP', 'Sip'])]
sns.boxplot(data=sip_only, x='age_group', y='amount_inr', ax=ax3, palette='Pastel1', showfliers=False)
ax3.set_title("SIP Ticket Size by Age Bracket", fontweight='bold', fontsize=10)

ax4 = fig.add_axes([0.55, 0.08, 0.40, 0.35])
tier_vol = df_tx.groupby('city_tier')['amount_inr'].sum()
ax4.pie(tier_vol, labels=tier_vol.index, autopct='%1.1f%%', colors=['#1b7837', '#7fbf7b'], explode=(0.05, 0), startangle=90)
ax4.set_title("T30 vs B30 Geographic Contribution", fontweight='bold', fontsize=10)

plt.savefig(SCREENSHOTS_DIR / "page3_investor_analytics.png", bbox_inches='tight')
plt.close()

# Page 4: SIP & Market Trends
fig = plt.figure(figsize=(14, 8), dpi=200)
fig.patch.set_facecolor('#f8f9fa')
plt.suptitle("BLUESTOCK FINTECH - PAGE 4: SIP & MARKET MACRO TRENDS", fontsize=16, fontweight='bold', y=0.98, color="#0d233a")

ax1 = fig.add_axes([0.06, 0.52, 0.88, 0.38])
df_sip['month_dt'] = pd.to_datetime(df_sip['month'])
ax1.plot(df_sip['month_dt'], df_sip['sip_inflow_crore'], color='#1f77b4', linewidth=2.5, marker='o', label='SIP Inflow (Rs. Cr)')
ax1.set_title("Monthly SIP Inflow Trajectory: 2022 - 2025", fontweight='bold', fontsize=10)
ax1.set_ylabel("SIP Inflow (Rs. Crore)")
ax1.grid(True, linestyle='--', alpha=0.5)

ax2 = fig.add_axes([0.06, 0.08, 0.42, 0.35])
sns.barplot(data=df_cat.groupby('category')['net_inflow_crore'].sum().reset_index().sort_values('net_inflow_crore', ascending=False).head(5),
            x='category', y='net_inflow_crore', ax=ax2, palette='Purples_r')
ax2.set_title("Top 5 Inflow Categories (FY24-25)", fontweight='bold', fontsize=10)
ax2.set_xticklabels(ax2.get_xticklabels(), rotation=20, ha='right', fontsize=8)

ax3 = fig.add_axes([0.55, 0.08, 0.40, 0.35])
piv = df_cat.pivot(index="category", columns="month", values="net_inflow_crore").fillna(0)
sns.heatmap(piv, cmap="YlGnBu", ax=ax3, cbar=False)
ax3.set_title("Category Net Inflows Heatmap", fontweight='bold', fontsize=10)
ax3.set_xticklabels(ax3.get_xticklabels(), rotation=45, fontsize=7)
ax3.set_yticklabels(ax3.get_yticklabels(), fontsize=7)

plt.savefig(SCREENSHOTS_DIR / "page4_sip_market_trends.png", bbox_inches='tight')
plt.close()

# Combine 4 PNGs into Dashboard.pdf
pdf_path = DASH_DIR / "Dashboard.pdf"
c = canvas.Canvas(str(pdf_path), pagesize=landscape(letter))
width, height = landscape(letter)

for img_name in ["page1_industry_overview.png", "page2_fund_performance.png", "page3_investor_analytics.png", "page4_sip_market_trends.png"]:
    img_file = SCREENSHOTS_DIR / img_name
    c.drawImage(str(img_file), 20, 20, width=width-40, height=height-40, preserveAspectRatio=True)
    c.showPage()

c.save()
print(f"Generated 4 screenshots and {pdf_path}")
