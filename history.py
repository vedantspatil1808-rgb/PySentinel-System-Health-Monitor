"""Store recent runs and summarise failures."""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path(__file__).resolve().parent / "history.json"
MAX_RUNS = 50


def load_history(path=HISTORY_FILE):
    """Return past runs, or an empty list if there are none."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except ValueError:
        backup = Path(path).with_suffix(".corrupt.json")
        Path(path).replace(backup)
        print(f"Warning: unreadable history moved to {backup.name}")
        return []
    return data if isinstance(data, list) else []


def save_run(results, path=HISTORY_FILE):
    """Append one run and keep only the newest MAX_RUNS."""
    runs = load_history(path)
    runs.append({"timestamp": datetime.now().isoformat(timespec="seconds"),
                 "results": results})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(runs[-MAX_RUNS:], f, indent=2)


def failure_counts(runs):
    """Count FAIL results per check, including checks that never failed."""
    counts = Counter()
    for run in runs:
        for result in run["results"]:
            counts[result["name"]] += result["status"] == "FAIL"
    return counts
