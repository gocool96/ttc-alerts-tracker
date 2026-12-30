# TTC service alerts tracker

**Question:** which Toronto transit routes have the most service disruptions?

## Status

Feed checked, no collection code yet. See [docs/FEED-CHECK.md](docs/FEED-CHECK.md):
the live alerts feed works without a key, but its licence is not confirmed.

## Plan

1. Check that a public TTC alert feed is free to use and has the fields needed.
2. Store each alert once, with the times it was first and last seen.
3. Use SQL to compare routes, hours, weekdays and weekly changes.
4. Show the results in a small dashboard.

## Limits to keep in mind

Alerts show disruptions that were announced. They are not a measure of how late
individual vehicles were.

## Read one snapshot (W3-2)

```
pip install -r requirements.txt
python scripts/read_snapshot.py     # reads the live feed once and prints a summary
python -m pytest                    # tests use the saved sample, not the network
```

`ttc_alerts/snapshot.py` downloads the feed once and returns a list of `Alert`
records. It keeps route alerts and accessibility alerts apart (`kind`), turns the
feed's "no end time" value into `None`, and raises `FeedError` if the feed has
the wrong shape, an alert without an id, or a repeated id. Nothing is saved yet.
That is the next task (W3-3).

## Store alerts (W3-3)

```
python scripts/run_once.py          # read the feed and save it to data/alerts.db
```

`ttc_alerts/store.py` keeps one row per alert id in SQLite (`data/alerts.db`,
not committed). Each snapshot does this:

- a new id is inserted with `first_seen` and `last_seen` set to the snapshot time
- a known id gets a new `last_seen` and any changed fields (severity, header...)
- an alert that was open and is missing from the snapshot gets `gone_at` set.
  That is the first snapshot where it was absent, so the real end was somewhere
  between `last_seen` and `gone_at`. If the alert comes back, `gone_at` is cleared
- an empty snapshot is refused, because it is more likely a broken download than
  a quiet network

Running the same snapshot twice adds no rows. How often to run it is W3-4.

## Schedule (W3-4)

Two cron jobs on the server, run by a separate user that has no other access:

```
*/30 * * * *  scripts/poll.sh            # read the feed twice an hour, save to data/alerts.db
55 23 * * *   scripts/publish_daily.sh   # once a day, write data/alerts.csv and commit if it changed
```

- Twice an hour is gentle. The TTC has no published terms for this feed, so the
  project reads it as little as it can and sends a clear User-Agent.
- The database is not committed. `data/alerts.csv` is, once a day, and only when
  it changed. It has one row per alert and no alert text.
- If the TTC asks us to stop, or the feed stops working, switch the job off and
  change source (see docs/FEED-CHECK.md).

Data source: Toronto Transit Commission (TTC) service alerts.
