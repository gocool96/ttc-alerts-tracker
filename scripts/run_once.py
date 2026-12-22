"""Read the live feed once and save it: python scripts/run_once.py [database]"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ttc_alerts.snapshot import fetch, taken_at  # noqa: E402
from ttc_alerts.store import connect, save_snapshot  # noqa: E402

if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "alerts.db"
    conn = connect(db)
    counts = save_snapshot(conn, fetch(), taken_at())
    total = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
    print("saved:", counts, "- alerts in database:", total)
