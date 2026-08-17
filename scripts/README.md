# Scripts Directory

Contains modular Python execution scripts:
- `live_nav_fetch.py`: Live NAV API fetcher from `mfapi.in`.
- `data_ingestion.py`: Ingests and validates schema consistency.
- `etl_pipeline.py`: Cleans datasets and populates SQLite Star Schema (`db/bluestock_mf.db`).
- `compute_metrics.py`: Computes CAGR, Sharpe, Sortino, Alpha, Beta, Max DD, and Scorecard.
- `advanced_analytics.py`: Historical VaR/CVaR, Rolling Sharpe, Cohort Tracking, and Sector HHI.
- `recommender.py`: Risk-profile based mutual fund recommendation CLI engine.
- `generate_notebooks.py`: Builds Jupyter Notebook files.
- `generate_dashboard_assets.py`: Exports dashboard screenshots and compiles `Dashboard.pdf`.
- `generate_final_report.py`: Compiles the 15-page `Final_Report.pdf` with ReportLab.
- `generate_presentation.py`: Builds the 12-slide `Presentation.pptx`.
