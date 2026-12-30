# PySentinel: System Health Snapshot

A command-line Python tool that shows what is using space in a folder and how healthy its disk is. Built for Week 1 of my Python Engineering internship at SkillMe.

## Problem

When a drive fills up, it is hard to tell which files are responsible, or how free space has changed over time. PySentinel answers both with one command.

## Features

- Total, used and free disk space, with a low-space warning
- Folder size and file count, including subfolders
- Largest files (top 5 by default)
- File count by extension
- Count of items that could not be read
- History in `health_log.txt`, one line per successful run
- Optional JSON report
- Option to ignore folders such as `.git`
- Asks again if the folder typed does not exist

## Requirements

Python 3.8 or newer. No packages to install.

## Usage

```bash
python monitor.py
```

Type a folder path, or press Enter for the current folder.

### Options

| Option | Purpose | Example |
|---|---|---|
| `--folder` | Scan without being asked | `--folder C:\Users` |
| `--top` | Number of largest files | `--top 10` |
| `--warn-below` | Low-space limit in percent (default 15) | `--warn-below 20` |
| `--ignore` | Folder names to leave out | `--ignore .git __pycache__` |
| `--json` | Save the full report | `--json report.json` |

## Sample output

From a small demo folder on a Linux test machine:

```
Scanning, please wait...
============================================================
PYSENTINEL - SYSTEM HEALTH SNAPSHOT
Time   : 2026-12-30 19:35:10
Folder : /tmp/demo
============================================================

DISK SPACE
  Total : 252.0 GB
  Used  : 12.8 GB
  Free  : 60.0 GB (23.8%)

FOLDER SUMMARY
  Size    : 3.2 MB
  Files   : 3
  Skipped : 0

LARGEST FILES
  1.     2.9 MB  video.mp4
  2.   390.6 KB  photos/trip.jpg
  3.     2.0 KB  notes.txt

FILES BY EXTENSION (top 10)
       1  .txt
       1  .mp4
       1  .jpg
============================================================
```

## How it works

1. `scan_folder` walks the folder once with `os.walk`, so large folders are not read repeatedly.
2. `collect_report` combines the scan with `shutil.disk_usage`.
3. `format_report` turns the result into readable text.
4. `append_log` adds one line in append mode, keeping history.

## Project structure

| File | Contents |
|---|---|
| `monitor.py` | The application |
| `test_monitor.py` | Automated tests |
| `.gitignore` | Keeps logs and cache files out of Git |

## Testing

```bash
python -m unittest -v
```

The 11 tests cover size formatting, scanning, sorting, extensions, ignored folders, unreadable files, the warning, logging, error messages, the repeat prompt and JSON export.

## Limitations

- Command line only.
- Links are not followed, and unreadable items are not included in totals.
- Sizes use 1 KB = 1024 bytes.

## Future improvements

- CSV export
- Compare a scan with the previous one

## Author

Vedant Patil
