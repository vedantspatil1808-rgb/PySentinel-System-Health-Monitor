"""Load and validate config.json."""

import json
from pathlib import Path


class ConfigError(Exception):
    pass


DEFAULTS = {
    "timeout": 5,
    "slow_ms": 1500,
    "disk_path": "/",
    "thresholds": {
        "cpu": {"warn": 75, "fail": 90},
        "memory": {"warn": 80, "fail": 92},
        "disk": {"warn": 80, "fail": 95},
    },
    "sites": [],
}


def load_config(path: str | Path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"Config file not found: {path}") from None
    except (OSError, ValueError) as exc:
        raise ConfigError(f"Could not read {path}: {exc}") from None
    if not isinstance(data, dict):
        raise ConfigError("Config must be a JSON object")

    config = {**DEFAULTS, **data}
    config["thresholds"] = {**DEFAULTS["thresholds"], **data.get("thresholds", {})}

    for key in ("timeout", "slow_ms"):
        if not isinstance(config[key], (int, float)) or config[key] <= 0:
            raise ConfigError(f"'{key}' must be a positive number")

    if not isinstance(config["sites"], list):
        raise ConfigError("'sites' must be a list")
    sites = []
    for entry in config["sites"]:
        site = {"url": entry} if isinstance(entry, str) else entry
        if not isinstance(site, dict) or not str(site.get("url", "")).startswith(
            ("http://", "https://")
        ):
            raise ConfigError(f"Invalid site entry: {entry!r}")
        sites.append(site)
    config["sites"] = sites
    return config
