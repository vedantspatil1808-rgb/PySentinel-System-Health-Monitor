"""PySentinel command-line entry point."""

import argparse
import logging
import os
import sys
import webbrowser

from config import ConfigError, load_checks
from history import failure_counts, load_history, save_run
from reports import write_csv, write_html
from uptime import append_uptime, uptime_report
from watch import watch
from website_check import WebsiteCheck

COLOURS = {"OK": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m"}
RESET = "\033[0m"


def print_summary():
    runs = load_history()
    if not runs:
        print("No history yet. Run the checks first.")
        return
    print(f"Failures over the last {len(runs)} run(s):")
    for name, count in failure_counts(runs).items():
        print(f"  {name}: {count}")


def print_uptime():
    report = uptime_report()
    if not report:
        print("No uptime data yet. Run the checks first.")
    for url, site in report.items():
        average = (f"{site['avg_ms']:.0f} ms" if site["avg_ms"] is not None
                   else "no response")
        print(f"{url}: {site['uptime']:.1f}% up over {site['checks']} check(s), "
              f"average {average}")


def run_checks(checks=None):
    checks = load_checks() if checks is None else checks
    results = []
    for check in checks:
        result = check.run()
        results.append(result)
        if isinstance(check, WebsiteCheck):
            append_uptime(check, result["status"])
    for result in results:
        status = result["status"]
        print(f"{COLOURS[status]}[{status:^4}]{RESET} "
              f"{result['name']}: {result['detail']}")
        logging.info("%s %s: %s", status, result["name"], result["detail"])
    save_run(results)
    return results


def main():
    parser = argparse.ArgumentParser(description="PySentinel system monitor")
    parser.add_argument("--summary", action="store_true",
                        help="show failure counts from history")
    parser.add_argument("--html", action="store_true",
                        help="export history to report.html")
    parser.add_argument("--csv", action="store_true",
                        help="export history to report.csv")
    parser.add_argument("--uptime", action="store_true",
                        help="show uptime and response time per website")
    parser.add_argument("command", nargs="?", choices=["watch"],
                        help="watch: run checks repeatedly")
    parser.add_argument("--every", type=int, default=60,
                        help="seconds between rounds in watch mode")
    parser.add_argument("--open", action="store_true",
                        help="open status.html after the first round")
    args = parser.parse_args()
    if args.every < 1:
        parser.error("--every must be 1 or more")
    logging.basicConfig(filename="pysentinel.log", level=logging.INFO,
                        format="%(asctime)s %(message)s")
    if os.name == "nt":
        os.system("")  # enables ANSI colours on Windows
    try:
        if args.uptime:
            print_uptime()
        elif args.summary:
            print_summary()
        elif args.html or args.csv:
            runs = load_history()
            if args.html:
                write_html(runs, "report.html")
                print("Saved report.html")
            if args.csv:
                write_csv(runs, "report.csv")
                print("Saved report.csv")
        elif args.command == "watch":
            opener = ((lambda page: webbrowser.open(page.as_uri()))
                      if args.open else None)
            watch(run_checks, args.every, opener)
        else:
            run_checks()
    except ConfigError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
