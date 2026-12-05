
import runpy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DASHBOARD_FILE = BASE_DIR / "dashboard" / "analytics.py"

runpy.run_path(str(DASHBOARD_FILE))
