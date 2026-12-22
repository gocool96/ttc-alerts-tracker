# Feed check (plan task W3-1)

Checked on 21 December 2026. Question: is there a public TTC alert feed that is
free to use, allowed to use, and has the fields this project needs?

## Result

There are two working public feeds. **No account, key or login is needed.**
The licence for them is **not confirmed**.

| Feed | URL | Format | Size |
|---|---|---|---|
| Live alerts (chosen) | `https://alerts.ttc.ca/api/alerts/live-alerts` | JSON | about 55 KB, 43 alerts when checked |
| GTFS-realtime alerts (backup) | `https://gtfsrt.ttc.ca/alerts/all` | GTFS-realtime (text form with `?format=text`) | about 36 KB |

The JSON feed is chosen because it has more fields: route type (subway,
streetcar, bus), severity, cause and a link between an alert and its route.

## What the JSON feed contains

- `routes`: 20 alerts on routes when checked, with id, route, route type,
  alert type, effect, severity, cause, header text, start and end stops, last
  updated time and an active period.
- `accessibility`: 23 elevator and escalator alerts with the same fields. Their
  `route` field is a list of routes served by that station, so they are **not**
  route disruptions and must be kept apart from the route analysis.
- Alert ids were unique within the response.
- Every alert had a start time. Most route alerts have **no end time** (the end
  is `0001-01-01T00:00:00Z`, meaning not set): 15 of 18 on 22 December. Many
  accessibility alerts do have one (11 of 16), because maintenance is scheduled.
  An end time is a planned time, not proof that the alert really ended. For
  alerts without one, the end has to be worked out by noticing when the alert
  disappears from the feed.
  (The first version of this note said no alert had an end time. That was wrong
  for the accessibility list, and was corrected in W3-2.)

Values seen at one moment (not a full list):

- route type: Subway, Streetcar, Bus (routes), Escalator and others (accessibility)
- effect: SIGNIFICANT_DELAYS, DETOUR, NO_SERVICE
- severity: Minor, Critical
- cause: ACCIDENT, CONSTRUCTION, MAINTENANCE, TECHNICAL_PROBLEM

## Things that need care

- **`alertType` is not reliable for "planned or not".** A detour caused by a
  collision was labelled `Planned`. Do not use it to separate planned from
  unplanned disruptions. Use `cause` instead, and check it on more data.
- **Branches:** one route can appear as `501` and `501B`. Decide whether to
  group them before counting by route.
- **Only announced disruptions.** An alert does not say how late any vehicle was.
- **Only the current state.** The feed has no history, so history exists only
  from the day we start saving it.

## Licence and terms: not confirmed

- The City of Toronto's open data page for the TTC realtime feed names the
  Open Government Licence - Toronto, but that page is marked **Retired** and
  does not mention the alerts addresses above.
- I found no terms of use for `alerts.ttc.ca`. It looks like the data behind the
  TTC website's own service alerts page, not a documented public API, so it may
  change or be restricted without notice.

Until that is resolved, this project will:

- poll gently (a few times an hour, not constantly) with a clear User-Agent
- keep only the fields needed, not whole responses
- credit the TTC as the source in the README
- stop or change source if the TTC asks, or if the feed stops working
- keep the GTFS-realtime feed as the fallback, and air quality data as the
  fallback project

## Sample

`tests/fixtures/live_alerts_sample.json` has 3 real alerts from the check, with
only the fields we plan to use. `tests/test_sample_shape.py` checks they are
all present, so a change in the feed shows up in a test.
