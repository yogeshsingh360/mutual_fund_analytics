"""
Mutual Fund Analytics Platform - Execution Pipeline Orchestrator

Executes end-to-end data processing workflow:
1. Live NAV API Fetch (mfapi.in)
2. Raw Data Ingestion & Quality Checks
3. ETL & Relational Database Load (bluestock_mf.db)
4. Performance Metrics Calculation & Visualizations
5. Advanced Quantitative Risk Modeling (VaR, CVaR, Cohort Analysis, HHI)
6. Fund Recommender Engine Execution
"""

import sys
import time
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"

def run_step(step_num: int, step_name: str, script_path: Path, args: list = None):
    print(f"\n--- [Step {step_num}] {step_name} ---")
    cmd = [sys.executable, str(script_path)] + (args if args else [])
    start_time = time.time()
    res = subprocess.run(cmd, cwd=str(BASE_DIR), capture_output=True, text=True)
    elapsed = time.time() - start_time
    
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr and res.returncode != 0:
        print("ERROR:", res.stderr.strip())
        
    if res.returncode == 0:
        print(f"[OK] Step {step_num} completed in {elapsed:.2f}s")
    else:
        print(f"[FAILED] Step {step_num} failed with exit code {res.returncode}")
        sys.exit(res.returncode)

def main():
    print("==========================================================")
    print(" Mutual Fund Analytics Platform - Execution Pipeline")
    print("==========================================================")
    
    # 1. Live NAV Fetch & Data Ingestion
    run_step(1, "Live API Fetch from mfapi.in", SCRIPTS_DIR / "live_nav_fetch.py")
    run_step(2, "Data Ingestion & Integrity Check", SCRIPTS_DIR / "data_ingestion.py")
    
    # 2. ETL & SQLite Database Creation
    run_step(3, "ETL Pipeline & SQLite Load", SCRIPTS_DIR / "etl_pipeline.py")
    
    # 3. Performance Metrics & Visualization
    run_step(4, "Performance Metrics & EDA Charts", SCRIPTS_DIR / "compute_metrics.py")
    
    # 4. Advanced Risk Analytics & Recommender
    run_step(5, "Advanced Risk Modeling (VaR, CVaR, HHI)", SCRIPTS_DIR / "advanced_analytics.py")
    run_step(6, "Fund Recommender Engine", SCRIPTS_DIR / "recommender.py", ["Moderate"])

    print("\n==========================================================")
    print(" Pipeline execution finished successfully!")
    print(f" - Database:          {BASE_DIR / 'db' / 'bluestock_mf.db'}")
    print(f" - Processed Data:    {BASE_DIR / 'data' / 'processed'}")
    print(f" - Visualizations:    {BASE_DIR / 'reports' / 'charts'}")
    print(f" - Interactive App:   run `streamlit run dashboard/app.py`")
    print("==========================================================")

if __name__ == "__main__":
    main()

