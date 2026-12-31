"""Save website results to uptime.csv and summarise them."""

import csv
from datetime import datetime
from pathlib import Path

from checks import FAIL

UPTIME_FILE = Path(__file__).resolve().parent / "uptime.csv"
FIELDS = ["time", "url", "status_code", "response_ms", "status"]


def append_uptime(check, status, path=UPTIME_FILE):
    """Add one row for a finished WebsiteCheck."""
    path = Path(path)
    new_file = not path.exists() or path.stat().st_size == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "time": datetime.now().isoformat(timespec="seconds"),
            "url": check.url,
            "status_code": check.status_code,
            "response_ms": check.response_ms,
            "status": status,
        })


def uptime_report(path=UPTIME_FILE):
    """Return uptime % and average response time for each site."""
    if not Path(path).exists():
        return {}
    sites = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            site = sites.setdefault(row["url"], {"checks": 0, "up": 0, "times": []})
            site["checks"] += 1
            site["up"] += row["status"] != FAIL
            if row["response_ms"]:
                site["times"].append(float(row["response_ms"]))
    return {
        url: {
            "checks": s["checks"],
            "uptime": 100 * s["up"] / s["checks"],
            "avg_ms": sum(s["times"]) / len(s["times"]) if s["times"] else None,
        }
        for url, s in sites.items()
    }
