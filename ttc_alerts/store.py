"""Store alerts once each, with when we first and last saw them.

One row per alert id in a SQLite table. Every snapshot does three things:
  1. A new id is inserted. first_seen and last_seen are the snapshot time.
  2. An id we already have gets last_seen, and any changed fields, updated.
  3. An id that was open but is missing from this snapshot gets gone_at set to
     this snapshot time. That is the first snapshot where it was absent, so the
     real end was at some time between last_seen and gone_at. If it comes back,
     gone_at is cleared.

Running the same snapshot twice changes nothing but last_seen, so it is safe to rerun.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, Sequence

from .snapshot import Alert, FeedError

SCHEMA = """
CREATE TABLE IF NOT EXISTS alerts (
    alert_id     TEXT PRIMARY KEY,
    kind         TEXT NOT NULL,
    route        TEXT NOT NULL,
    route_type   TEXT NOT NULL,
    effect       TEXT NOT NULL,
    severity     TEXT NOT NULL,
    cause        TEXT NOT NULL,
    header       TEXT NOT NULL,
    last_updated TEXT NOT NULL,
    start        TEXT NOT NULL,
    end_planned  TEXT,
    first_seen   TEXT NOT NULL,
    last_seen    TEXT NOT NULL,
    gone_at      TEXT
)
"""

CHANGEABLE = ("effect", "severity", "cause", "header", "last_updated", "end_planned")


def connect(path) -> sqlite3.Connection:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.execute(SCHEMA)
    return conn


def save_snapshot(conn: sqlite3.Connection, alerts: Sequence[Alert], seen_at: str) -> Dict[str, int]:
    """Record one snapshot. Returns counts of new, updated and gone alerts."""
    if not alerts:
        # An empty feed is more likely a broken feed than a quiet network.
        raise FeedError("snapshot has no alerts, refusing to mark everything as gone")

    new = updated = 0
    with conn:
        for alert in alerts:
            row = conn.execute("SELECT %s FROM alerts WHERE alert_id = ?" % ", ".join(CHANGEABLE),
                               (alert.alert_id,)).fetchone()
            values = (alert.effect, alert.severity, alert.cause, alert.header, alert.last_updated, alert.end)
            if row is None:
                conn.execute(
                    "INSERT INTO alerts (alert_id, kind, route, route_type, effect, severity, cause, header,"
                    " last_updated, start, end_planned, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (alert.alert_id, alert.kind, alert.route, alert.route_type, alert.effect, alert.severity,
                     alert.cause, alert.header, alert.last_updated, alert.start, alert.end, seen_at, seen_at))
                new += 1
            else:
                if tuple(row) != values:
                    updated += 1
                conn.execute(
                    "UPDATE alerts SET effect=?, severity=?, cause=?, header=?, last_updated=?, end_planned=?,"
                    " last_seen=?, gone_at=NULL WHERE alert_id=?", values + (seen_at, alert.alert_id))

        placeholders = ", ".join("?" * len(alerts))
        gone = conn.execute(
            "UPDATE alerts SET gone_at = ? WHERE gone_at IS NULL AND alert_id NOT IN (%s)" % placeholders,
            (seen_at,) + tuple(alert.alert_id for alert in alerts)).rowcount
    return {"new": new, "updated": updated, "gone": gone}
