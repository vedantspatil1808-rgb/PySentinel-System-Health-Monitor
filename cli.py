"""Command-line interface."""

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from . import __version__
from .checks import FAIL, OK, WARN, CheckResult, WebsiteCheck, system_checks
from .config import ConfigError, load_config
from .storage import append_results, build_report

COLORS = {OK: "\033[32m", WARN: "\033[33m", FAIL: "\033[31m"}


def show(result: CheckResult) -> None:
    label = f"{result.status:<4}"
    if sys.stdout.isatty():
        label = f"{COLORS[result.status]}{label}\033[0m"
    print(f"[{label}] {result.name:<45} {result.detail}")


def run_once(config: dict, csv_path: str) -> list[CheckResult]:
    system = [c.run() for c in system_checks(config["thresholds"], config["disk_path"])]
    sites = [
        WebsiteCheck(
            s["url"],
            timeout=config["timeout"],
            slow_ms=config["slow_ms"],
            expected_word=s.get("expected_word"),
        )
        for s in config["sites"]
    ]
    # Check sites in parallel so one slow site does not delay the rest.
    with ThreadPoolExecutor(max_workers=8) as pool:
        web = list(pool.map(lambda check: check.run(), sites))

    print("\n--- System ---")
    for result in system:
        show(result)
    print("\n--- Websites ---")
    for result in web:
        show(result)

    try:
        append_results(csv_path, web)
    except OSError as exc:
        print(f"Could not save history: {exc}", file=sys.stderr)
    return system + web


def print_report(csv_path: str) -> int:
    try:
        report = build_report(csv_path)
    except FileNotFoundError:
        print("No history yet. Run 'python -m pysentinel check' first.")
        return 1
    print(f"{'Site':<45} {'Checks':>6} {'Uptime':>8} {'Avg ms':>8}")
    for url, s in report.items():
        avg = f"{s['avg_ms']:.0f}" if s["avg_ms"] is not None else "-"
        print(f"{url:<45} {s['checks']:>6} {s['uptime']:>7.1f}% {avg:>8}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pysentinel", description=__doc__)
    parser.add_argument("command", choices=["check", "watch", "report"])
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--csv", default="uptime.csv")
    parser.add_argument("--interval", type=int, default=60, help="seconds (watch)")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    if args.command == "report":
        return print_report(args.csv)
    if args.interval < 1:
        parser.error("--interval must be at least 1")

    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        return 2

    try:
        while True:
            results = run_once(config, args.csv)
            if args.command == "check":
                return int(any(r.status == FAIL for r in results))
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0
