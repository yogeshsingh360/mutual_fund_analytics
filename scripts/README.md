# Scripts Directory

Contains modular Python execution scripts:
- `live_nav_fetch.py`: Live NAV API fetcher from `mfapi.in`.
- `data_ingestion.py`: Ingests raw datasets and performs schema integrity validation.
- `etl_pipeline.py`: Cleans datasets and populates SQLite Star Schema (`db/bluestock_mf.db`) defined in `sql/schema.sql`.
- `compute_metrics.py`: Computes CAGR, Sharpe, Sortino, Alpha, Beta, Max Drawdown, and Composite Scorecard.
- `advanced_analytics.py`: Historical VaR/CVaR, Rolling Sharpe, Cohort Tracking, and Sector HHI concentration.
- `recommender.py`: Risk-profile based mutual fund recommendation CLI engine.

