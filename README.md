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
