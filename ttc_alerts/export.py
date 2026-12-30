"""Write the alerts table to a small CSV that can be committed.

The database stays on the server. The CSV has one row per alert and leaves out the
alert text, because the analysis only needs route, effect, cause and the times.
"""

from __future__ import annotations

import csv
import io
import sqlite3
from pathlib import Path

COLUMNS = ("alert_id", "kind", "route", "route_type", "effect", "severity", "cause",
           "start", "end_planned", "first_seen", "last_seen", "gone_at")


def render(conn: sqlite3.Connection) -> str:
    rows = conn.execute("SELECT %s FROM alerts ORDER BY first_seen, alert_id" % ", ".join(COLUMNS))
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    for row in rows:
        writer.writerow(["" if value is None else value for value in row])
    return out.getvalue()


def export_csv(conn: sqlite3.Connection, path) -> bool:
    """Write the CSV. Returns True if the file changed, False if it was already up to date."""
    path = Path(path)
    text = render(conn)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")
    return True
