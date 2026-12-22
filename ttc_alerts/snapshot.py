"""Read one snapshot of the TTC live alerts feed.

The feed returns two lists: `routes` (disruptions on a route) and
`accessibility` (elevator and escalator problems at stations). They are kept
apart with the `kind` field, because an elevator alert is not a route disruption
(see docs/FEED-CHECK.md).
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

FEED_URL = "https://alerts.ttc.ca/api/alerts/live-alerts"
NOT_SET = "0001-01-01T00:00:00Z"  # the feed's way of saying "no end time"


class FeedError(Exception):
    """The feed answered, but not with something we can trust."""


@dataclass(frozen=True)
class Alert:
    alert_id: str
    kind: str                 # "route" or "accessibility"
    route: str
    route_type: str
    effect: str
    severity: str
    cause: str
    header: str
    last_updated: str
    start: str
    end: Optional[str]        # None when the feed gives no end time


def _alert(raw: Dict[str, Any], kind: str) -> Alert:
    period = raw.get("activePeriod") or {}
    end = period.get("end")
    return Alert(
        alert_id=str(raw["id"]),
        kind=kind,
        route=str(raw.get("route") or ""),
        route_type=str(raw.get("routeType") or ""),
        effect=str(raw.get("effect") or ""),
        severity=str(raw.get("severity") or ""),
        cause=str(raw.get("cause") or ""),
        header=str(raw.get("headerText") or ""),
        last_updated=str(raw.get("lastUpdated") or ""),
        start=str(period.get("start") or ""),
        end=None if end in (None, "", NOT_SET) else str(end),
    )


def parse(data: Any) -> List[Alert]:
    """Turn the feed's JSON into a list of alerts. Raises FeedError if the shape is wrong."""
    if not isinstance(data, dict) or not isinstance(data.get("routes"), list) \
            or not isinstance(data.get("accessibility"), list):
        raise FeedError("feed is missing the 'routes' or 'accessibility' list")
    alerts: List[Alert] = []
    for key, kind in (("routes", "route"), ("accessibility", "accessibility")):
        for raw in data[key]:
            if not isinstance(raw, dict) or not raw.get("id"):
                raise FeedError("an alert in '%s' has no id" % key)
            alerts.append(_alert(raw, kind))
    ids = [alert.alert_id for alert in alerts]
    if len(ids) != len(set(ids)):
        raise FeedError("the feed repeats an alert id")
    return alerts


def fetch(session: Optional[requests.Session] = None, timeout: int = 30) -> List[Alert]:
    """Download the feed once and parse it."""
    client = session or requests
    response = client.get(FEED_URL, timeout=timeout, headers={"User-Agent": "ttc-alerts-tracker"})
    response.raise_for_status()
    try:
        data = response.json()
    except ValueError as error:
        raise FeedError("feed is not JSON") from error
    return parse(data)


def taken_at() -> str:
    """The time we read the feed, in UTC, to the second."""
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
