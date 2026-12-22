"""Tests for storing alerts. An in-memory database is used, so nothing touches disk."""

import dataclasses

import pytest

from ttc_alerts.snapshot import Alert, FeedError
from ttc_alerts.store import connect, save_snapshot


def alert(alert_id, **changes):
    base = Alert(alert_id=alert_id, kind="route", route="501", route_type="Streetcar", effect="DETOUR",
                 severity="Minor", cause="ACCIDENT", header="501: detour", last_updated="t0",
                 start="2026-12-21T08:00:00Z", end=None)
    return dataclasses.replace(base, **changes)


def rows(conn):
    conn.row_factory = None
    return {r[0]: r for r in conn.execute("SELECT alert_id, first_seen, last_seen, gone_at, severity FROM alerts")}


@pytest.fixture
def conn():
    return connect(":memory:")


def test_new_alerts_are_stored_with_first_and_last_seen(conn):
    counts = save_snapshot(conn, [alert("1"), alert("2")], "T1")
    assert counts == {"new": 2, "updated": 0, "gone": 0}
    assert rows(conn)["1"][1:4] == ("T1", "T1", None)


def test_same_alert_in_a_later_snapshot_is_one_row_with_a_new_last_seen(conn):
    save_snapshot(conn, [alert("1")], "T1")
    counts = save_snapshot(conn, [alert("1")], "T2")
    assert counts == {"new": 0, "updated": 0, "gone": 0}
    assert len(rows(conn)) == 1
    assert rows(conn)["1"][1:3] == ("T1", "T2")


def test_rerunning_the_same_snapshot_adds_nothing(conn):
    for _ in range(3):
        save_snapshot(conn, [alert("1"), alert("2")], "T1")
    assert len(rows(conn)) == 2


def test_changed_fields_are_updated_and_counted(conn):
    save_snapshot(conn, [alert("1")], "T1")
    counts = save_snapshot(conn, [alert("1", severity="Critical", last_updated="t5")], "T2")
    assert counts["updated"] == 1
    assert rows(conn)["1"][4] == "Critical"
    assert rows(conn)["1"][1] == "T1"  # first_seen never moves


def test_alert_missing_from_a_snapshot_is_marked_gone_once(conn):
    save_snapshot(conn, [alert("1"), alert("2")], "T1")
    assert save_snapshot(conn, [alert("1")], "T2")["gone"] == 1
    assert rows(conn)["2"][3] == "T2"
    assert save_snapshot(conn, [alert("1")], "T3")["gone"] == 0
    assert rows(conn)["2"][3] == "T2"  # still the first snapshot where it was absent


def test_alert_that_comes_back_is_no_longer_gone(conn):
    save_snapshot(conn, [alert("1"), alert("2")], "T1")
    save_snapshot(conn, [alert("1")], "T2")
    save_snapshot(conn, [alert("1"), alert("2")], "T3")
    assert rows(conn)["2"][2:4] == ("T3", None)


def test_empty_snapshot_is_refused_and_changes_nothing(conn):
    save_snapshot(conn, [alert("1")], "T1")
    with pytest.raises(FeedError):
        save_snapshot(conn, [], "T2")
    assert rows(conn)["1"][3] is None
