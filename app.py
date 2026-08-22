"""
Mutual Fund Analytics Platform - Streamlit Root Entrypoint
Allows zero-configuration deployment on Streamlit Cloud, Hugging Face Spaces, and Docker.
"""

import os
import sys
from pathlib import Path

# Ensure root directory and scripts directory are in Python path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Delegate execution to dashboard/app.py
dashboard_app = ROOT_DIR / "dashboard" / "app.py"
if dashboard_app.exists():
    with open(dashboard_app, "r", encoding="utf-8") as f:
        code = compile(f.read(), str(dashboard_app), "exec")
        exec(code, globals())
else:
    raise FileNotFoundError(f"Dashboard app file not found at {dashboard_app}")
