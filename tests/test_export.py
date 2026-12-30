"""Tests for the CSV export."""

import csv
import dataclasses

from ttc_alerts.export import COLUMNS, export_csv, render
from ttc_alerts.snapshot import Alert
from ttc_alerts.store import connect, save_snapshot


def alert(alert_id, **changes):
    base = Alert(alert_id=alert_id, kind="route", route="501", route_type="Streetcar", effect="DETOUR",
                 severity="Minor", cause="ACCIDENT", header="501: a long alert text", last_updated="t0",
                 start="2026-12-21T08:00:00Z", end=None)
    return dataclasses.replace(base, **changes)


def test_csv_has_one_row_per_alert_and_no_alert_text(tmp_path):
    conn = connect(":memory:")
    save_snapshot(conn, [alert("2"), alert("1")], "2026-12-22T10:00:00Z")
    path = tmp_path / "alerts.csv"
    assert export_csv(conn, path) is True
    rows = list(csv.DictReader(path.open(newline="", encoding="utf-8")))
    assert [row["alert_id"] for row in rows] == ["1", "2"]
    assert list(rows[0].keys()) == list(COLUMNS)
    assert "long alert text" not in path.read_text(encoding="utf-8")
    assert rows[0]["end_planned"] == "" and rows[0]["gone_at"] == ""


def test_second_export_with_no_change_says_so(tmp_path):
    conn = connect(":memory:")
    save_snapshot(conn, [alert("1")], "T1")
    path = tmp_path / "alerts.csv"
    export_csv(conn, path)
    assert export_csv(conn, path) is False


def test_a_new_snapshot_changes_the_file(tmp_path):
    conn = connect(":memory:")
    save_snapshot(conn, [alert("1")], "T1")
    path = tmp_path / "alerts.csv"
    export_csv(conn, path)
    save_snapshot(conn, [alert("1")], "T2")  # last_seen moves
    assert export_csv(conn, path) is True


def test_empty_table_gives_only_the_header():
    assert render(connect(":memory:")).strip() == ",".join(COLUMNS)
