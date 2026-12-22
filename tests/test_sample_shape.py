"""Checks that the saved sample of the live feed has every field we plan to use.

If the TTC changes the feed, a fresh sample will fail this test first.
"""

import json
from pathlib import Path

SAMPLE = Path(__file__).parent / "fixtures" / "live_alerts_sample.json"
NEEDED = ["id", "route", "routeType", "alertType", "effect", "severity",
          "headerText", "lastUpdated", "activePeriod"]


def alerts():
    data = json.loads(SAMPLE.read_text(encoding="utf-8"))
    return data["routes"] + data["accessibility"]


def test_sample_has_alerts():
    assert len(alerts()) == 3


def test_every_alert_has_the_fields_we_need():
    for alert in alerts():
        for field in NEEDED:
            assert alert.get(field) not in (None, ""), "{0} missing {1}".format(alert["id"], field)


def test_active_period_has_a_start_and_an_end_field():
    for alert in alerts():
        assert {"start", "end"} <= set(alert["activePeriod"])
