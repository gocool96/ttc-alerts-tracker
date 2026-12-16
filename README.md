# TTC service alerts tracker

**Question:** which Toronto transit routes have the most service disruptions?

## Status

Not started. No code yet.

## Plan

1. Check that a public TTC alert feed is free to use and has the fields needed.
2. Store each alert once, with the times it was first and last seen.
3. Use SQL to compare routes, hours, weekdays and weekly changes.
4. Show the results in a small dashboard.

## Limits to keep in mind

Alerts show disruptions that were announced. They are not a measure of how late
individual vehicles were.
