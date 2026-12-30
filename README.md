# TTC service alerts tracker

**Question:** which Toronto transit routes have the most service disruptions, and
when do they happen?

The TTC's live alerts feed only shows what is wrong right now. It keeps no history.
This project reads the feed twice an hour, saves each alert once, and builds the
history so the question can be answered with SQL.

## Status

Collecting since 30 December 2026. On the first day the feed held 25 alerts:
15 route alerts and 10 accessibility alerts. That is far too little to say
anything about routes yet. The SQL analysis comes after a few weeks of data.

## What the data can tell us

- **Which routes are named in alerts most often**, and for which effect (for
  example significant delays or a detour).
- **When alerts start**, by hour and weekday, using `first_seen`.
- **How long an alert stayed in the feed**, as a range: it was there from
  `first_seen` to `last_seen`, and gone by `gone_at`.
- **Causes seen over time**: maintenance, accidents, construction, technical problems.
- **How many alerts the network had**, week by week.

## What the data cannot tell us

- **How late a vehicle really was.** An alert is an announcement, not a measurement.
  A route with no alert may still have run late.
- **The real end time of an alert.** Most route alerts have no end time. We only
  know the first poll where an alert was missing, so the end is somewhere between
  `last_seen` and `gone_at`. With polls 30 minutes apart, that range is up to 30
  minutes wide. A few alerts carry a planned end (`end_planned`), which is a plan,
  not proof of when the problem ended.
- **Anything from before 30 December 2026.** The feed has no history.
- **Anything between two polls.** An alert that appears and disappears within 30
  minutes can be missed.
- **Whether `alertType` ("Planned" or not) can be trusted.** A detour caused by a
  collision was labelled Planned. Use `cause` instead (see docs/FEED-CHECK.md).
- **Route 501 versus 501B.** Branches appear as separate route names. They must be
  grouped before counting by route.
- **Route disruptions from elevator and escalator alerts.** Accessibility alerts
  list every route that serves a station, so they are kept apart (`kind`) and
  must not be counted as route disruptions.

## The data

`data/alerts.csv` is committed once a day, only when it changed. One row per alert.
It has no alert text.

| Column | Meaning |
|---|---|
| alert_id | The TTC's id for the alert |
| kind | `route` or `accessibility` |
| route | Route number, or the list of routes for an accessibility alert |
| route_type | Subway, Streetcar, Bus, Escalator, ... |
| effect | For example SIGNIFICANT_DELAYS, DETOUR, NO_SERVICE |
| severity | Minor or Critical |
| cause | For example MAINTENANCE, ACCIDENT, CONSTRUCTION |
| start | Start time given by the TTC |
| end_planned | End time given by the TTC, empty if none |
| first_seen | First poll where we saw the alert |
| last_seen | Latest poll where we saw it |
| gone_at | First poll where it was missing, empty while it is still there |

All times are UTC.

## How it works

1. `scripts/poll.sh` runs every 30 minutes. It reads the feed once
   (`ttc_alerts/snapshot.py`) and saves it to SQLite (`ttc_alerts/store.py`).
2. A new alert id is inserted. A known id gets a new `last_seen` and any changed
   fields. An alert that was open and is missing from the snapshot gets `gone_at`.
   Running the same snapshot twice adds no rows.
3. An empty or wrongly shaped feed is refused, so a broken download cannot mark
   every alert as ended.
4. `scripts/publish_daily.sh` runs once a day. It writes `data/alerts.csv` and
   commits it only if it changed. The database is not committed.

The jobs run from cron on a small server, under a separate user.

```
*/30 * * * *  scripts/poll.sh
55 23 * * *   scripts/publish_daily.sh
```

## Run it yourself

```
pip install -r requirements.txt
python scripts/read_snapshot.py       # read the live feed once and print a summary
python scripts/run_once.py            # read it and save to data/alerts.db
python scripts/export_csv.py          # write data/alerts.csv from the database
python -m pytest                      # 27 tests, none use the network
```

## Source and licence

Data source: Toronto Transit Commission (TTC) service alerts
(`https://alerts.ttc.ca/api/alerts/live-alerts`). No key or account is needed.

**The licence is not confirmed.** The City of Toronto's open data page for TTC
real-time data is marked Retired and does not mention this address, and there are
no published terms for it. It looks like the data behind the TTC website's own
alerts page, not a documented API, so it may change or be restricted without
notice. This project therefore reads it only twice an hour, sends a clear
User-Agent, keeps only the fields it needs, and will stop or change source if the
TTC asks. Details: [docs/FEED-CHECK.md](docs/FEED-CHECK.md).

## Project layout

```
ttc_alerts/snapshot.py    read one snapshot of the feed
ttc_alerts/store.py       save alerts, first seen, last seen, gone
ttc_alerts/export.py      write the small CSV
scripts/                  poll, publish, and one-off scripts
tests/                    27 tests and a saved sample of the feed
docs/FEED-CHECK.md        what the feed contains, and its licence status
```
