# PySentinel – System Health Monitor

PySentinel is a lightweight command-line Python utility that generates a structured system health snapshot for any target directory. It reports drive-level disk capacity, recursively scans folder sizes, highlights the largest files, summarizes file extensions, and appends a single-line summary to a log file after each run.

Built strictly with the Python standard library—no third-party installations required.

## Problem Statement

Running out of storage often happens silently until installations, builds, or updates fail. Manually checking drive capacity, walking nested folders, locating oversized files, and tracking changes over time is slow and error-prone. PySentinel automates these checks in one repeatable CLI report.

## Objectives

- Deliver a clean, readable, PEP 8-aligned Python CLI tool.
- Separate drive-level capacity metrics (`shutil.disk_usage`) from folder-level scan statistics (`os.walk`).
- Handle unreadable paths (`PermissionError`, `OSError`) and invalid user inputs gracefully without crashing.
- Maintain an append-only audit trail for historical comparison.

## Features

- **Drive & Disk Usage Summary:** Reports total, used, and free space in readable units along with free-space percentage.
- **Recursive Directory Analysis:** Calculates total scanned size, accessible file count, and skipped-item count.
- **Top Largest Files:** Ranks accessible files in descending order by size.
- **Extension Breakdown:** Groups file counts by lowercase extension (with a fallback label for files without extensions).
- **Timestamped Reporting:** Stamps every snapshot using `datetime.now()`.
- **Append-Only Logging:** Appends one summary line per run to `health_log.txt` without overwriting prior history.
- **Interactive Path Validation:** Defaults to the current working directory on `Enter` and re-prompts or exits cleanly on invalid paths.

## Tech Stack

- **Language:** Python 3.x
- **Dependencies:** None (Standard Library only: `os`, `shutil`, `datetime`, `collections`)

## Project Structure

```text
PySentinel-System-Health-Monitor/
├── monitor.py        # CLI entry point, scanning, formatting, and logging logic
├── health_log.txt    # Local append-only run summary log (recommended in .gitignore)
├── .gitignore        # Excludes cache/log artifacts from version control
└── README.md         # Project documentation

PySentinel – System Health Monitor

A Python-based system monitoring application developed as part of my SkillMe Python Engineering Internship.

Features

- Disk space monitoring (Total, Used and Free).
- Folder size calculation.
- Identifies the top 5 largest files.
- Converts bytes into readable storage units.
- File extension analysis.
- Automatic timestamped logging.
- Error handling for invalid folder paths.

Technologies

- Python 3
- OS
- Shutil
- Pathlib
- Datetime
- Heapq
- Collections

How to Run

python monitor.py

Project Structure

PySentinel/
├── monitor.py
├── README.md
├── .gitignore
└── health_log.txt

Learning Outcomes

- Python functions and modular programming.
- File handling and directory management.
- Exception handling.
- System storage monitoring.
- Data processing and sorting.

Author: Vedant Patil

Internship: SkillMe – Python Engineering
