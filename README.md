# PySentinel: System Monitor (Week 2)

A small, configurable monitoring tool. Each check is a class that reports OK, WARN or FAIL.
Requires Python 3.8+ and no third-party packages.

## Usage
    python main.py              # run all checks
    python main.py --summary    # failure counts from history
    python main.py --html       # export report.html
    python main.py --csv        # export report.csv
    python -m unittest          # run tests

## Configuration
Edit `config.json` to change thresholds and folders. Relative paths start from the config file's folder.
`FileAgeCheck` watches the `backups` folder; point it at your own backup location.

## Structure
| File | Purpose |
|---|---|
| `checks.py` | `Check` base class and subclasses |
| `config.py` | Loads the config and builds checks |
| `history.py` | Keeps the last 50 runs |
| `system_checks.py` | CPU and memory checks (Windows and Linux) |
| `reports.py` | HTML and CSV export |
| `main.py` | Command-line interface |

Each run is also written to `pysentinel.log`.

To add a check, write a `Check` subclass in `checks.py` and add an entry to `config.json`.
