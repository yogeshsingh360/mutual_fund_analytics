"""
================================================================================
BLUESTOCK FINTECH - MUTUAL FUND ANALYTICS PLATFORM
MASTER END-TO-END EXECUTION PIPELINE (run_pipeline.py)
================================================================================
Executes complete 7-Day Capstone Workflow:
1. Ingestion & Live API Fetch (mfapi.in)
2. Data Cleansing & SQLite Star Schema Generation (bluestock_mf.db)
3. 10 Analytical SQL Query Verification (queries.sql)
4. Exploratory Data Analysis & Chart Generation (15+ charts)
5. Fund Performance Engine & Composite Scorecard Ranking
6. Advanced Risk Engine (VaR, CVaR, Rolling Sharpe, Cohorts, HHI)
7. Multi-Page Dashboard Screenshots & Dashboard.pdf Compilation
8. Final Executive PDF Report (ReportLab) & 12-Slide Presentation (PPTX)
================================================================================
"""

import sys
import time
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"

def run_step(step_num: int, step_name: str, script_path: Path, args: list = None):
    print("\n" + "=" * 80)
    print(f"[STEP {step_num}] {step_name.upper()}")
    print("=" * 80)
    cmd = [sys.executable, str(script_path)] + (args if args else [])
    start_time = time.time()
    res = subprocess.run(cmd, cwd=str(BASE_DIR), capture_output=True, text=True)
    elapsed = time.time() - start_time
    
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr and res.returncode != 0:
        print("ERROR:", res.stderr.strip())
        
    if res.returncode == 0:
        print(f"--> [SUCCESS] Step {step_num} completed in {elapsed:.2f}s")
    else:
        print(f"--> [FAILED] Step {step_num} failed with return code {res.returncode}")
        sys.exit(res.returncode)

def main():
    print("*" * 80)
    print("  STARTING BLUESTOCK MUTUAL FUND ANALYTICS PLATFORM PIPELINE")
    print("*" * 80)
    
    # 1. Live NAV Fetch & Data Ingestion
    run_step(1, "Live API Fetch from mfapi.in", SCRIPTS_DIR / "live_nav_fetch.py")
    run_step(2, "Data Ingestion & Integrity Validation", SCRIPTS_DIR / "data_ingestion.py")
    
    # 2. ETL & SQLite Star Schema
    run_step(3, "ETL Data Cleaning & SQLite Database Load", SCRIPTS_DIR / "etl_pipeline.py")
    
    # 3. Performance Metrics & EDA Visualizations
    run_step(4, "EDA Charts & Fund Performance Metrics Calculation", SCRIPTS_DIR / "compute_metrics.py")
    
    # 4. Advanced Analytics & Recommender
    run_step(5, "Advanced Risk Modeling (VaR, CVaR, Cohorts, HHI)", SCRIPTS_DIR / "advanced_analytics.py")
    run_step(6, "Fund Recommender Execution (Profile: Moderate)", SCRIPTS_DIR / "recommender.py", ["Moderate"])
    
    # 5. Jupyter Notebooks Generation
    run_step(7, "Generate 5 Structured Jupyter Notebooks", SCRIPTS_DIR / "generate_notebooks.py")
    
    # 6. Dashboard Assets
    run_step(8, "Generate Dashboard Screenshots & Dashboard.pdf", SCRIPTS_DIR / "generate_dashboard_assets.py")
    
    # 7. Final Report & Presentation
    run_step(9, "Compile 15-Page Final PDF Report", SCRIPTS_DIR / "generate_final_report.py")
    run_step(10, "Compile 12-Slide Presentation Deck (.pptx)", SCRIPTS_DIR / "generate_presentation.py")

    print("\n" + "*" * 80)
    print("  ALL 10 PIPELINE STEPS COMPLETED SUCCESSFULLY!")
    print(f"  - Database:      {BASE_DIR / 'db' / 'bluestock_mf.db'}")
    print(f"  - Processed CSV: {BASE_DIR / 'data' / 'processed'}")
    print(f"  - Visual Charts: {BASE_DIR / 'reports' / 'charts'}")
    print(f"  - Final Report:  {BASE_DIR / 'reports' / 'Final_Report.pdf'}")
    print(f"  - Presentation:  {BASE_DIR / 'reports' / 'Presentation.pptx'}")
    print(f"  - Dashboard PDF: {BASE_DIR / 'dashboard' / 'Dashboard.pdf'}")
    print(f"  - Interactive BI App: run `streamlit run dashboard/app.py`")
    print("*" * 80)

if __name__ == "__main__":
    main()
