"""PySentinel, Week 1: System Health Snapshot.

Reports disk space, folder size, the largest files and file types for a folder,
warns when disk space is low and appends a one-line summary to health_log.txt.
Uses only the Python standard library.
"""

import argparse
import heapq
import json
import os
import shutil
import sys
from collections import Counter
from datetime import datetime

BYTES_PER_GB = 1024 ** 3
LOG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "health_log.txt")


def scan_folder(path, ignore=()):
    """Walk path once and return (files, skipped).

    files is a list of (size_in_bytes, filepath) tuples. skipped counts files
    and subfolders that could not be read. Links are not followed, and folders
    named in ignore are left out.
    """
    files = []
    errors = []
    for root, dirs, names in os.walk(path, onerror=errors.append):
        dirs[:] = [d for d in dirs if d not in ignore]
        for name in names:
            filepath = os.path.join(root, name)
            try:
                if not os.path.islink(filepath):
                    files.append((os.path.getsize(filepath), filepath))
            except OSError as error:  # includes PermissionError
                errors.append(error)
    return files, len(errors)


def disk_usage(path):
    """Return (total, used, free) space, in GB, of the disk that holds path."""
    return tuple(value / BYTES_PER_GB for value in shutil.disk_usage(path))


def folder_size(path):
    """Return the combined size, in bytes, of all files under path."""
    return sum(size for size, _ in scan_folder(path)[0])


def largest_files(path, n):
    """Return the n biggest files as (size, filepath) tuples, largest first."""
    return heapq.nlargest(n, scan_folder(path)[0])


def count_extensions(files):
    """Count file extensions in (size, filepath) tuples, ignoring case."""
    return Counter(
        os.path.splitext(filepath)[1].lower() or "(no extension)"
        for _, filepath in files)


def human_size(num_bytes):
    """Turn a byte count into readable text, e.g. 5242880 -> '5.0 MB'."""
    size = num_bytes / 1024
    for unit in ("KB", "MB", "GB"):
        if round(size, 1) < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def collect_report(folder, top=5, warn_below=15.0, ignore=()):
    """Gather every health check for folder into one dictionary."""
    total, used, free = disk_usage(folder)
    files, skipped = scan_folder(folder, ignore)
    free_percent = free / total * 100
    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "folder": folder,
        "disk_gb": {"total": total, "used": used, "free": free},
        "free_percent": free_percent,
        "low_disk": free_percent < warn_below,
        "folder_bytes": sum(size for size, _ in files),
        "file_count": len(files),
        "skipped": skipped,
        "largest": heapq.nlargest(top, files),
        "extensions": dict(count_extensions(files).most_common()),
    }


def format_report(report):
    """Return the report as readable text."""
    line = "=" * 60
    disk = report["disk_gb"]
    rows = [
        line,
        "PYSENTINEL - SYSTEM HEALTH SNAPSHOT",
        f"Time   : {report['time']}",
        f"Folder : {report['folder']}",
        line,
        "",
        "DISK SPACE",
        f"  Total : {disk['total']:.1f} GB",
        f"  Used  : {disk['used']:.1f} GB",
        f"  Free  : {disk['free']:.1f} GB ({report['free_percent']:.1f}%)",
    ]
    if report["low_disk"]:
        rows.append("  WARNING: free disk space is low.")
    rows += [
        "",
        "FOLDER SUMMARY",
        f"  Size    : {human_size(report['folder_bytes'])}",
        f"  Files   : {report['file_count']}",
        f"  Skipped : {report['skipped']}",
        "",
        "LARGEST FILES",
    ]
    for rank, (size, filepath) in enumerate(report["largest"], start=1):
        name = os.path.relpath(filepath, report["folder"])
        rows.append(f"  {rank}. {human_size(size):>10}  {name}")
    if not report["largest"]:
        rows.append("  No files found.")
    rows += ["", "FILES BY EXTENSION (top 10)"]
    for extension, count in list(report["extensions"].items())[:10]:
        rows.append(f"  {count:>6}  {extension}")
    if not report["extensions"]:
        rows.append("  No files found.")
    rows.append(line)
    return "\n".join(rows)


def append_log(log_file, report):
    """Add exactly one summary line to the log, keeping older lines."""
    with open(log_file, "a", encoding="utf-8", errors="replace") as log:
        log.write(
            f"{report['time']} | free disk: {report['free_percent']:.1f}% | "
            f"folder size: {human_size(report['folder_bytes'])} | "
            f"folder: {report['folder']}\n")


def clean_path(text):
    """Turn typed text into a full path. Empty text means current folder."""
    # Windows "Copy as path" wraps the path in quotes, so remove them.
    text = text.strip().strip('"')
    return os.path.abspath(os.path.expanduser(text or "."))


def ask_folder():
    """Keep asking until the user gives a folder that exists."""
    while True:
        folder = clean_path(
            input("Folder to scan (press Enter for current folder): "))
        if os.path.isdir(folder):
            return folder
        print(f"Sorry, I couldn't find a folder at: {folder}")
        print("Please try again, or press Ctrl+C to quit.")


def positive_int(text):
    """Accept only whole numbers above zero."""
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def parse_args(argv=None):
    """Read the optional command-line settings."""
    parser = argparse.ArgumentParser(description="System health snapshot.")
    parser.add_argument("--folder", help="folder to scan (skips the question)")
    parser.add_argument("--top", type=positive_int, default=5,
                        help="number of largest files to show (default: 5)")
    parser.add_argument("--warn-below", type=float, default=15.0,
                        help="warn when free disk %% is below this")
    parser.add_argument("--ignore", nargs="*", default=[],
                        help="folder names to leave out, e.g. .git")
    parser.add_argument("--json", metavar="FILE",
                        help="also save the full report as JSON")
    return parser.parse_args(argv)


def main(argv=None):
    """Run one health check. Return 0 on success and 1 on failure."""
    args = parse_args(argv)
    # Avoid a crash on file names the terminal cannot display.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        if args.folder is None:
            folder = ask_folder()
        else:
            folder = clean_path(args.folder)
        os.listdir(folder)  # fails for missing or locked folders
        print("Scanning, please wait...")
        report = collect_report(
            folder, args.top, args.warn_below, set(args.ignore))
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 1
    except OSError as error:
        print(f"Sorry, that folder could not be read: {error}")
        return 1

    print(format_report(report))
    try:
        append_log(LOG_FILE, report)
        print(f"Summary saved to {LOG_FILE}")
        if args.json:
            with open(args.json, "w", encoding="utf-8") as handle:
                json.dump(report, handle, indent=2)
            print(f"JSON report saved to {args.json}")
    except OSError as error:
        print(f"The report is complete, but saving failed: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
