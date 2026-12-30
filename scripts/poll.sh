#!/usr/bin/env bash
# Run every 30 minutes by cron. Reads the TTC feed once and saves it to the database.
# Nothing is committed here.
set -euo pipefail
cd "$(dirname "$0")/.."
date -u "+--- %Y-%m-%d %H:%M UTC"
.venv/bin/python -B scripts/run_once.py
