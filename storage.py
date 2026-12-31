"""CSV history and uptime reporting."""

import csv
from pathlib import Path

from .checks import FAIL, CheckResult

FIELDS = ["time", "url", "status_code", "response_ms", "status"]


def append_results(path: str | Path, results: list[CheckResult]) -> None:
    path = Path(path)
    new_file = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for r in results:
            writer.writerow(
                {
                    "time": r.time,
                    "url": r.name,
                    "status_code": r.status_code,
                    "response_ms": r.response_ms,
                    "status": r.status,
                }
            )


def build_report(path: str | Path) -> dict[str, dict]:
    """Uptime counts OK and WARN as up. Average uses rows that got a response."""
    totals: dict[str, dict] = {}
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            site = totals.setdefault(row["url"], {"checks": 0, "up": 0, "times": []})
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
        for url, s in totals.items()
    }
