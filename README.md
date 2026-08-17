# Bluestock Fintech — Mutual Fund Analytics Platform
### End-to-End Data Engineering, Quantitative Risk Engine & Interactive BI Intelligence
**Domain:** Mutual Fund / Quantitative WealthTech  
**Author:** Intern / Data Analyst Team — Bluestock Fintech  
**Date:** June 2026 | **Version:** v1.0 Production  

---

## 📌 Executive Overview
India's mutual fund industry manages over **Rs. 81 Lakh Crore ($970B+ USD) in AUM** across 1,908 schemes and 26.12 crore investor folios as of December 2025. With monthly SIP inflows reaching an all-time record of **Rs. 31,002 Crore**, individual investors and advisors require an enterprise-grade analytics platform to overcome data fragmentation and evaluate funds on an objective, risk-adjusted basis.

The **Bluestock Mutual Fund Analytics Platform** ingests 10 core datasets (~87,000+ data points) spanning 40 bluechip mutual funds, cleanses and models them into a normalized SQLite star schema (`bluestock_mf.db`), calculates Modern Portfolio Theory (MPT) risk statistics, computes a proprietary **Composite Fund Scorecard (0–100)**, provides an interactive multi-page BI dashboard, and delivers institutional-grade executive reports.

---

## 🏗️ Repository Architecture

```
bluestock_mf_capstone/
├── data/
│   ├── raw/                           # Original 10 CSVs + 6 live fetched NAV CSVs (mfapi.in)
│   └── processed/                     # Cleaned datasets, computed metrics, scorecard CSVs
├── db/
│   └── bluestock_mf.db                # SQLite 3 Relational Star Schema database (indexed)
├── notebooks/
│   ├── 01_data_ingestion.ipynb        # Day 1: API ingestion & AMFI code reconciliation
│   ├── 02_data_cleaning.ipynb         # Day 2: Data cleaning & SQL database verification
│   ├── 03_eda_analysis.ipynb          # Day 3: Exploratory Data Analysis & visual insights
│   ├── 04_performance_analytics.ipynb # Day 4: Performance risk calculations & rankings
│   └── 05_advanced_analytics.ipynb    # Day 6: VaR, CVaR, Cohort analysis & HHI index
├── scripts/
│   ├── live_nav_fetch.py              # Fetches live NAV from mfapi.in REST API
│   ├── data_ingestion.py              # Ingestion & data quality validation engine
│   ├── etl_pipeline.py                # Master ETL pipeline & SQLite loader
│   ├── compute_metrics.py             # Computes CAGR, Sharpe, Sortino, Alpha, Beta, Max DD
│   ├── advanced_analytics.py          # 95% Historical VaR/CVaR, Rolling Sharpe, Cohorts, HHI
│   ├── recommender.py                 # Risk-matched fund recommendation CLI
│   ├── generate_notebooks.py          # Generates structured Jupyter Notebooks
│   ├── generate_dashboard_assets.py   # Generates 4 dashboard screenshots & Dashboard.pdf
│   ├── generate_final_report.py       # Compiles 15-page PDF report (ReportLab)
│   └── generate_presentation.py       # Compiles 12-slide presentation (.pptx)
├── sql/
│   ├── schema.sql                     # SQLite DDL creating tables and performance indices
│   └── queries.sql                    # 10 analytical SQL queries
├── dashboard/
│   ├── app.py                         # Streamlit multi-page interactive BI dashboard
│   ├── Dashboard.pdf                  # 4-page exported dashboard PDF
│   └── screenshots/                   # 4 high-resolution page screenshots
├── reports/
│   ├── Final_Report.pdf               # Comprehensive 15-page executive PDF report
│   ├── Presentation.pptx              # 12-slide executive presentation deck
│   ├── data_dictionary.md             # Complete data dictionary and schema reference
│   ├── data_quality_report.txt        # Day 1 ingestion validation output
│   ├── sql_query_results.txt          # Day 2 SQL query execution logs
│   └── charts/                        # 15+ publication-quality PNG charts
├── run_pipeline.py                    # Master one-click end-to-end execution runner
├── requirements.txt                   # Project dependencies
└── README.md                          # Comprehensive project documentation
```

---

## ⚡ Quick Start & Setup Instructions

### 1. Environment Installation
Ensure Python 3.10+ is installed on your system.
```bash
pip install -r requirements.txt
```

### 2. Execute Master End-to-End Pipeline
Run the master runner to execute all 10 pipeline steps sequentially:
```bash
python run_pipeline.py
```
This automatically:
1. Fetches live NAV feeds from `mfapi.in`
2. Cleanses and transforms 10 raw datasets
3. Builds and populates the SQLite Star Schema (`db/bluestock_mf.db`)
4. Computes CAGR (1Y, 3Y, 5Y), Sharpe, Sortino, Alpha, Beta, and Max Drawdown
5. Generates 15+ publication-quality charts in `reports/charts/`
6. Computes VaR (95%), CVaR, Rolling 90-day Sharpe, and Cohort analyses
7. Generates 5 Jupyter Notebooks in `notebooks/`
8. Produces `dashboard/Dashboard.pdf` and 4 high-res screenshots
9. Compiles the 15-page `reports/Final_Report.pdf`
10. Compiles the 12-slide `reports/Presentation.pptx`

### 3. Launch the Interactive BI Dashboard
```bash
streamlit run dashboard/app.py
```

### 4. Run Fund Recommendation CLI
```bash
# Options: Low, Moderate, High, Very High
python scripts/recommender.py Moderate
```

---

## 📊 Database Schema (Star Schema)

The database `db/bluestock_mf.db` implements a 3NF dimension / denormalized fact model:
- **`dim_fund`** (40 rows): Master metadata, expense ratio, risk grade, fund manager (`amfi_code` PK).
- **`dim_date`** (2,373 rows): Full calendar dimension (`date_id` PK).
- **`fact_nav`** (46,000 rows): Daily historical NAV and daily percentage returns.
- **`fact_transactions`** (32,778 rows): Investor transactions, ticket sizes, demographics, T30 vs B30 classification.
- **`fact_performance`** (40 rows): Pre-calculated risk and return metrics.
- **`fact_portfolio`** (322 rows): Stock-level portfolio holdings, weights, and sectors.
- **`fact_aum`** (90 rows): Quarterly AUM trends of top 10 AMCs.
- **`fact_sip_industry`** (48 rows): Industry-wide monthly SIP inflows and active accounts.

---

## 🏆 Bluestock Composite Fund Scorecard Formula

$$\text{Composite Score} = 0.30 \times \text{Rank}_{3\text{Y Return}} + 0.25 \times \text{Rank}_{\text{Sharpe}} + 0.20 \times \text{Rank}_{\alpha} + 0.15 \times \text{Rank}_{\text{Expense (Inv)}} + 0.10 \times \text{Rank}_{\text{MaxDD (Inv)}}$$

### Top 5 Mutual Funds Ranked by Bluestock Score:
| AMFI Code | Scheme Name | Category | 3Y CAGR | Sharpe | Alpha | TER % | Score (0-100) |
|---|---|---|---|---|---|---|---|
| **148567** | Mirae Asset Large Cap Fund - Regular - Growth | Large Cap | 31.28% | 1.64 | 26.98% | 1.46% | **84.38** |
| **120843** | Kotak Flexicap Fund - Regular - Growth | Flexi Cap | 25.66% | 1.46 | 27.33% | 1.45% | **79.75** |
| **120504** | ICICI Pru Bluechip Fund - Direct - Growth | Large Cap | 28.37% | 1.11 | 21.19% | 0.80% | **77.69** |
| **120503** | ICICI Pru Bluechip Fund - Regular - Growth | Large Cap | 26.54% | 1.09 | 20.35% | 1.49% | **76.50** |
| **125497** | HDFC Top 100 Fund - Direct Plan - Growth | Large Cap | 28.45% | 1.05 | 22.84% | 0.92% | **75.12** |

---

## 📈 Key Findings & Strategic Takeaways

1. **AUM Concentration:** Top 3 AMCs (SBI MF @ Rs. 12.5L Cr, ICICI Pru MF @ Rs. 10.74L Cr, HDFC MF @ Rs. 9.3L Cr) control over 40% of total industry assets.
2. **SIP Acceleration:** Monthly SIP gross inflow surged from Rs. 11,517 Cr in Jan 2022 to **Rs. 31,002 Cr in Dec 2025** (+169% growth).
3. **B30 Market Depth:** Beyond Top 30 cities now drive **31.8% of total transactional volume**, demonstrating deepening retail adoption across tier-2 and tier-3 regions.
4. **Direct Plan Compounding Advantage:** Direct plans save investors **0.65% to 1.10% annually** in expense ratios, compounding into 8–15% higher wealth over a 10-year horizon.
5. **SIP Attrition Alert:** The platform's continuity engine flagged accounts with transaction lapses > 35 days for proactive automated retention interventions.

---

## 📄 Deliverables Summary Matrix

| # | Deliverable | Format | Location | Status |
|---|---|---|---|---|
| **D1** | Master ETL Pipeline | Python `.py` | `scripts/etl_pipeline.py`, `live_nav_fetch.py` | ✅ Complete |
| **D2** | SQLite Database & SQL Suite | `.db` + `.sql` | `db/bluestock_mf.db`, `sql/queries.sql` | ✅ Complete |
| **D3** | EDA Notebook & 15+ Visual Charts | `.ipynb` + `.png` | `notebooks/03_eda_analysis.ipynb`, `reports/charts/` | ✅ Complete |
| **D4** | Fund Performance Analytics & CSVs | `.ipynb` + `.csv` | `scripts/compute_metrics.py`, `data/processed/` | ✅ Complete |
| **D5** | Interactive BI Dashboard & PDF | `.py` + `.pdf` | `dashboard/app.py`, `dashboard/Dashboard.pdf` | ✅ Complete |
| **D6** | Advanced Risk Engine & Recommender | `.py` + `.ipynb` | `scripts/advanced_analytics.py`, `recommender.py` | ✅ Complete |
| **D7** | Final Executive Report & Presentation | `.pdf` + `.pptx` | `reports/Final_Report.pdf`, `Presentation.pptx` | ✅ Complete |

---
*© 2026 Bluestock Fintech Pvt. Ltd. Confidential and Proprietary.*
