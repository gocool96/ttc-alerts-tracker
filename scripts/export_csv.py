"""Write data/alerts.csv from the database: python scripts/export_csv.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ttc_alerts.export import export_csv  # noqa: E402
from ttc_alerts.store import connect  # noqa: E402

if __name__ == "__main__":
    changed = export_csv(connect(ROOT / "data" / "alerts.db"), ROOT / "data" / "alerts.csv")
    print("alerts.csv updated" if changed else "alerts.csv already up to date")
