"""Load config.json and build check objects from it."""

import json
from pathlib import Path

import system_checks  # noqa: F401  (registers checks)
from checks import Check

BASE_DIR = Path(__file__).resolve().parent


class ConfigError(Exception):
    """Raised when config.json is missing or invalid."""


def load_checks(config_path=BASE_DIR / "config.json"):
    """Return a list of check objects. Relative paths follow the config file."""
    config_path = Path(config_path).resolve()
    try:
        with open(config_path, encoding="utf-8") as f:
            entries = json.load(f)["checks"]
        checks = []
        for entry in entries:
            options = dict(entry)
            cls = Check.registry[options.pop("type")]
            path = Path(options.get("path", ".")).expanduser()
            options["path"] = config_path.parent / path
            checks.append(cls(**options))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ConfigError(f"Invalid config {config_path.name}: {error!r}") from error
    return checks
