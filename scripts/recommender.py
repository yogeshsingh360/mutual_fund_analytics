"""
Bluestock Fintech - Mutual Fund Recommendation Engine
Matches investor risk profiles with optimal risk-adjusted mutual funds.
"""

import sys
from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

def recommend_funds(risk_appetite: str = "Moderate", top_n: int = 3) -> pd.DataFrame:
    """
    Recommend top N mutual funds based on investor risk profile.
    
    Parameters:
    - risk_appetite: 'Low', 'Moderate', 'High', 'Very High'
    - top_n: Number of top recommendations to return
    """
    risk_mapping = {
        "low": ["Low", "Moderately Low"],
        "moderate": ["Moderate", "Moderately High"],
        "high": ["High", "Very High"],
        "very high": ["Very High"]
    }
    
    target_grades = risk_mapping.get(risk_appetite.strip().lower(), ["Moderate"])
    
    scorecard_path = PROCESSED_DIR / "fund_scorecard.csv"
    if scorecard_path.exists():
        df_score = pd.read_csv(scorecard_path)
    else:
        conn = sqlite3.connect(DB_PATH)
        df_score = pd.read_sql_query("""
            SELECT f.amfi_code, f.scheme_name, f.fund_house, f.category, f.sub_category, f.plan,
                   f.risk_category, p.return_3yr_pct, p.sharpe_ratio, p.alpha, p.expense_ratio_pct,
                   p.max_drawdown_pct, p.morningstar_rating
            FROM dim_fund f
            JOIN fact_performance p ON f.amfi_code = p.amfi_code
        """, conn)
        conn.close()

    # Filter matching risk grades
    matched = df_score[df_score['risk_category'].str.lower().isin([g.lower() for g in target_grades])].copy()
    if matched.empty:
        matched = df_score.copy()
        
    # Sort by Sharpe ratio and composite score
    sort_col = 'composite_score' if 'composite_score' in matched.columns else 'sharpe_ratio'
    top_recommendations = matched.sort_values(sort_col, ascending=False).head(top_n)
    
    return top_recommendations

def display_recommendations(risk_appetite: str = "Moderate"):
    recs = recommend_funds(risk_appetite)
    print("=" * 80)
    print(f"BLUESTOCK FINTECH - FUND RECOMMENDATION ENGINE")
    print(f"Investor Risk Profile: {risk_appetite.upper()}")
    print("=" * 80)
    
    cols = ['amfi_code', 'scheme_name', 'sub_category', 'cagr_3yr_pct', 'sharpe_ratio', 'alpha', 'expense_ratio_pct', 'composite_score']
    avail_cols = [c for c in cols if c in recs.columns]
    print(recs[avail_cols].to_string(index=False))
    print("=" * 80)
    return recs

if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else "Moderate"
    display_recommendations(profile)
