#!/usr/bin/env bash
# Run once a day by cron. Writes data/alerts.csv and commits it only when it changed.
set -euo pipefail
cd "$(dirname "$0")/.."
date -u "+--- %Y-%m-%d %H:%M UTC"
git pull --quiet --rebase
.venv/bin/python -B scripts/export_csv.py

git add data/alerts.csv
if git diff --cached --quiet; then
    echo "no change, nothing to commit"
else
    git commit --quiet -m "Data: TTC alerts up to $(date -u +%F)"
    git push --quiet
    echo "pushed"
fi
