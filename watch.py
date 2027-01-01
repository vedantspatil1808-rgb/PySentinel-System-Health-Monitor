"""Week 4: scheduled monitoring, alerts and the HTML status page."""

import os
import time
from datetime import datetime
from html import escape
from pathlib import Path

from checks import FAIL
from config import ConfigError, load_checks
from uptime import uptime_report

BASE_DIR = Path(__file__).resolve().parent
ALERT_LOG = BASE_DIR / "alerts.log"
STATUS_FILE = BASE_DIR / "status.html"
THRESHOLD = 2
COLOURS = {"OK": "#1a7f37", "WARN": "#9a6700", "FAIL": "#cf222e"}


class AlertTracker:
    """Alert once after repeated FAILs; announce when the check recovers."""

    def __init__(self, threshold=THRESHOLD, log_path=ALERT_LOG):
        self.threshold = threshold
        self.log_path = log_path
        self.fail_counts = {}  # {check_name: consecutive failures}
        self.alerting = set()

    def update(self, result):
        """Process one result and return the message raised, or None."""
        name = result["name"]
        if result["status"] != FAIL:
            self.fail_counts[name] = 0
            if name not in self.alerting:
                return None
            self.alerting.remove(name)
            return self._emit(f"RECOVERED: {name} is OK again")

        self.fail_counts[name] = self.fail_counts.get(name, 0) + 1
        if self.fail_counts[name] < self.threshold or name in self.alerting:
            return None
        self.alerting.add(name)
        return self._emit(f"ALERT: {name} failed {self.fail_counts[name]} "
                          f"times in a row ({result['detail']})")

    def _emit(self, text):
        message = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
        print(message, flush=True)
        with open(self.log_path, "a", encoding="utf-8") as log:
            log.write(message + "\n")
        return message


def write_status(results, path=STATUS_FILE, refresh=60, uptime=None):
    """Write a self-refreshing page with the latest result of every check."""
    uptime = uptime or {}
    checked = f"{datetime.now():%Y-%m-%d %H:%M:%S}"
    rows = ""
    for result in results:
        name, status = result["name"], result["status"]
        percent = f"{uptime[name]['uptime']:.1f}%" if name in uptime else "-"
        rows += (f"<tr><td>{escape(name)}</td>"
                 f'<td><b style="background:{COLOURS[status]}">{status}</b></td>'
                 f"<td>{escape(result['detail'])}</td><td>{percent}</td>"
                 f"<td>{checked}</td></tr>\n")
    failing = sum(result["status"] == FAIL for result in results)
    summary = f"{failing} check(s) failing" if failing else "No failing checks"
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="{refresh}">
<title>PySentinel Status</title>
<style>
body {{ font-family: system-ui, sans-serif; background:#0f172a; color:#e2e8f0; margin:40px; }}
table {{ width:100%; border-collapse:collapse; background:#1e293b; }}
th, td {{ text-align:left; padding:10px 12px; border-bottom:1px solid #334155; }}
b {{ padding:3px 10px; border-radius:99px; color:#fff; }}
</style></head><body>
<h1>PySentinel Status</h1><p>{summary}</p>
<table><tr><th>Check</th><th>Status</th><th>Details</th><th>Uptime</th><th>Last checked</th></tr>
{rows}</table></body></html>
"""
    temp = f"{path}.tmp"
    with open(temp, "w", encoding="utf-8") as f:
        f.write(page)
    os.replace(temp, path)  # the browser never sees a half-written page


def watch(run_checks, every=60, on_first_page=None):
    """Run all checks in a loop until Ctrl+C.

    The config is reloaded every round, so edits apply without a restart.
    """
    tracker = AlertTracker()
    checks = load_checks()
    rounds = 0
    print(f"Watching every {every}s. Press Ctrl+C to stop.")
    try:
        while True:
            if rounds:
                time.sleep(every)
                try:
                    checks = load_checks()
                except ConfigError as error:
                    print(f"{error}\nKeeping the previous config.")
            rounds += 1
            print(f"\nRound {rounds}")
            results = run_checks(checks)
            for result in results:
                tracker.update(result)
            write_status(results, refresh=every, uptime=uptime_report())
            if rounds == 1 and on_first_page:
                on_first_page(STATUS_FILE)
    except KeyboardInterrupt:
        print(f"\nStopped after {rounds} round(s). Goodbye!")
