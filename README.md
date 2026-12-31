# PySentinel: Automated Web Intelligence & System Monitor

A command-line monitor for system health (CPU, memory, disk) and website uptime.

## Features

- OK / WARN / FAIL status for every check
- Separate handling of timeouts, connection failures and other request errors
- Expected-word check to catch pages that load but show an error
- Parallel website checks
- CSV history with uptime percentage and average response time
- Validated JSON configuration and unit tests

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Usage

```bash
python -m pysentinel check                 # run all checks once
python -m pysentinel watch --interval 60   # repeat until Ctrl+C
python -m pysentinel report                # uptime summary
python -m pytest                           # tests
```

`check` exits with 0 (no failures), 1 (at least one FAIL) or 2 (bad config).
The sample config includes one made-up URL, so expect one FAIL.

## Structure

| File | Purpose |
|---|---|
| `pysentinel/checks.py` | `SystemCheck` and `WebsiteCheck` |
| `pysentinel/config.py` | Config loading and validation |
| `pysentinel/storage.py` | CSV history and report |
| `pysentinel/cli.py` | Commands and output |

## Report rules

Uptime counts OK and WARN as up. Average response time includes only requests
that received a response.
