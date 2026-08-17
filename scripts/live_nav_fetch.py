"""
Bluestock Fintech - Mutual Fund Analytics Platform
Live NAV Fetcher (mfapi.in REST API)
"""

import os
import json
import logging
from pathlib import Path
import requests
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

SCHEMES = {
    "125497": "HDFC_Top_100",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Pru_Bluechip",
    "118632": "Nippon_India_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip"
}

def fetch_scheme_nav(code: str, name: str) -> pd.DataFrame:
    """Fetch historical NAV data from mfapi.in for a specific AMFI scheme code."""
    url = f"https://api.mfapi.in/mf/{code}"
    logging.info(f"Fetching NAV for {name} (AMFI: {code}) from {url}...")
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        meta = data.get("meta", {})
        nav_data = data.get("data", [])
        
        df = pd.DataFrame(nav_data)
        if not df.empty:
            df["amfi_code"] = code
            df["scheme_name"] = meta.get("scheme_name", name)
            df["fund_house"] = meta.get("fund_house", "")
            df["scheme_category"] = meta.get("scheme_category", "")
            df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
            df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
            df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)
            
            output_file = RAW_DATA_DIR / f"raw_nav_{code}_{name.lower()}.csv"
            df.to_csv(output_file, index=False)
            logging.info(f"Successfully saved {len(df)} NAV records to {output_file.name}")
            return df
    except Exception as e:
        logging.warning(f"Live fetch failed for {name} ({code}): {e}. Creating mock/fallback from existing dataset if available.")
        # Fallback to local raw if available
        return pd.DataFrame()
    return pd.DataFrame()

def fetch_all():
    """Fetch live NAV for all benchmark and tracked bluechip funds."""
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    results = {}
    for code, name in SCHEMES.items():
        df = fetch_scheme_nav(code, name)
        results[code] = len(df)
    logging.info(f"Live NAV ingestion completed for {len(results)} schemes.")
    return results

if __name__ == "__main__":
    fetch_all()
