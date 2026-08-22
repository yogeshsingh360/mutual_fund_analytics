"""
Mutual Fund Analytics Platform - Data Ingestion & Quality Validation Module
"""

import os
import glob
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
REPORTS_DIR = BASE_DIR / "reports"

def inspect_datasets():
    """Load all raw CSVs and produce summary stats and data quality checks."""
    csv_files = sorted(glob.glob(str(RAW_DATA_DIR / "*.csv")))
    print("--------------------------------------------------------------------------------")
    print(f"Data Ingestion & Integrity Check ({len(csv_files)} datasets found)")
    print("--------------------------------------------------------------------------------")
    
    datasets = {}
    report_lines = ["# Data Ingestion & Quality Validation Report\n"]
    
    for fpath in csv_files:
        fname = Path(fpath).name
        try:
            df = pd.read_csv(fpath)
            datasets[fname] = df
            summary_str = f"File: {fname} | Rows: {df.shape[0]:,} | Cols: {df.shape[1]}"
            print(summary_str)
            report_lines.append(f"### {fname}\n- **Dimensions**: {df.shape[0]:,} rows × {df.shape[1]} columns\n- **Columns**: `{', '.join(df.columns)}`\n- **Null Values**: {df.isnull().sum().to_dict()}\n")
        except Exception as e:
            print(f"Error reading {fname}: {e}")
            
    # Key validation: Check if AMFI codes in fund_master exist in nav_history
    if "01_fund_master.csv" in datasets and "02_nav_history.csv" in datasets:
        master_df = datasets["01_fund_master.csv"]
        nav_df = datasets["02_nav_history.csv"]
        
        master_codes = set(master_df["amfi_code"].astype(str).unique())
        nav_codes = set(nav_df["amfi_code"].astype(str).unique())
        
        overlap = master_codes.intersection(nav_codes)
        missing_in_nav = master_codes - nav_codes
        
        val_summary = (
            f"\n--- AMFI Code Validation ---\n"
            f"Total schemes in Master: {len(master_codes)}\n"
            f"Schemes with NAV history: {len(overlap)}\n"
            f"Coverage: {len(overlap)/len(master_codes)*100:.1f}%\n"
        )
        if missing_in_nav:
            val_summary += f"Missing in NAV: {missing_in_nav}\n"
        else:
            val_summary += "All master AMFI codes successfully mapped in NAV history!\n"
            
        print(val_summary)
        report_lines.append(f"## Master Scheme Alignment\n{val_summary}\n")
        
    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(REPORTS_DIR / "data_quality_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
        
    print(f"Data quality report saved to {REPORTS_DIR / 'data_quality_report.txt'}")
    return datasets

if __name__ == "__main__":
    inspect_datasets()
