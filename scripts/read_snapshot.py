"""Read the live feed once and print a summary: python scripts/read_snapshot.py"""

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ttc_alerts.snapshot import fetch, taken_at  # noqa: E402

if __name__ == "__main__":
    alerts = fetch()
    print("read at", taken_at(), "-", len(alerts), "alerts")
    for kind, count in sorted(collections.Counter(a.kind for a in alerts).items()):
        print("  %-14s %d" % (kind, count))
    for effect, count in collections.Counter(a.effect for a in alerts if a.kind == "route").most_common():
        print("  route effect %-22s %d" % (effect, count))
