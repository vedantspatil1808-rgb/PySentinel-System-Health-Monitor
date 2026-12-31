# PySentinel: Web and System Monitor (Week 3)

A small, configurable monitoring tool. Each check is a class that reports OK, WARN or FAIL.
Requires Python 3.8+ and the `requests` library.

## Setup
    pip install -r requirements.txt

## Usage
    python main.py              # run all checks
    python main.py --uptime     # uptime % and average response per site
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
| `website_check.py` | `WebsiteCheck`: status, speed and expected word |
| `uptime.py` | Saves results to `uptime.csv` and builds the report |

## Website monitoring
Add URLs to `sites` in `config.json`. A 2xx response is OK, a slow one is WARN, and errors,
bad status codes or a missing expected word are FAIL. Uptime counts OK and WARN as up.
The sample list includes one made-up URL, so expect one FAIL.

Each run is also written to `pysentinel.log`.

To add a check, write a `Check` subclass in `checks.py` and add an entry to `config.json`.
## Internship

This project was built during the remote [Python internship](https://www.skill-me-intern.in/internships/python?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe Python internship](https://img.shields.io/static/v1?label=SkillMe&message=Python%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=5131)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=5131
## Internship

This project was built during the remote [Python internship](https://www.skill-me-intern.in/internships/python?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe Python internship](https://img.shields.io/static/v1?label=SkillMe&message=Python%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=5131)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=5131
