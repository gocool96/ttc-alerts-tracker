"""Tests for reading one snapshot. They use the saved sample, never the network."""

import copy
import json
from pathlib import Path

import pytest

from ttc_alerts import snapshot

SAMPLE = Path(__file__).parent / "fixtures" / "live_alerts_sample.json"


def data():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def test_parse_reads_every_alert_and_keeps_the_two_kinds_apart():
    alerts = snapshot.parse(data())
    assert len(alerts) == 3
    kinds = sorted(alert.kind for alert in alerts)
    assert kinds.count("route") + kinds.count("accessibility") == 3
    assert kinds.count("accessibility") >= 1


def test_fields_are_copied_across():
    alert = next(a for a in snapshot.parse(data()) if a.alert_id == "82899")
    assert alert.kind == "route"
    assert alert.route == "501"
    assert alert.route_type == "Streetcar"
    assert alert.effect == "DETOUR"
    assert alert.severity == "Critical"
    assert alert.cause == "ACCIDENT"
    assert alert.start == "2026-12-21T08:23:51.127Z"


def test_unset_end_time_becomes_none_and_a_set_one_is_kept():
    ends = {alert.alert_id: alert.end for alert in snapshot.parse(data())}
    assert ends["82899"] is None
    assert ends["82901"] is None
    assert ends["82906"] == "2026-12-21T15:00:00Z"


def test_a_real_end_time_is_kept():
    feed = data()
    feed["routes"][0]["activePeriod"]["end"] = "2026-12-22T10:00:00Z"
    assert snapshot.parse(feed)[0].end == "2026-12-22T10:00:00Z"


@pytest.mark.parametrize("bad", [None, [], {}, {"routes": []}, {"routes": {}, "accessibility": []}])
def test_wrong_shape_is_rejected(bad):
    with pytest.raises(snapshot.FeedError):
        snapshot.parse(bad)


def test_alert_without_id_is_rejected():
    feed = data()
    del feed["routes"][0]["id"]
    with pytest.raises(snapshot.FeedError):
        snapshot.parse(feed)


def test_repeated_id_is_rejected():
    feed = data()
    feed["accessibility"].append(copy.deepcopy(feed["routes"][0]))
    with pytest.raises(snapshot.FeedError):
        snapshot.parse(feed)


class FakeResponse:
    def __init__(self, payload=None, bad_json=False):
        self.payload, self.bad_json = payload, bad_json

    def raise_for_status(self):
        pass

    def json(self):
        if self.bad_json:
            raise ValueError("not json")
        return self.payload


class FakeSession:
    def __init__(self, response):
        self.response, self.calls = response, []

    def get(self, url, **kwargs):
        self.calls.append(url)
        return self.response


def test_fetch_asks_the_feed_once_and_parses_it():
    session = FakeSession(FakeResponse(data()))
    assert len(snapshot.fetch(session)) == 3
    assert session.calls == [snapshot.FEED_URL]


def test_fetch_rejects_a_page_that_is_not_json():
    with pytest.raises(snapshot.FeedError):
        snapshot.fetch(FakeSession(FakeResponse(bad_json=True)))
