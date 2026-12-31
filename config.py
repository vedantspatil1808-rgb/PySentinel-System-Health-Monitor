"""Load config.json and build check objects from it."""

import json
from pathlib import Path

import system_checks  # noqa: F401  (registers checks)
from checks import Check
from website_check import WebsiteCheck

BASE_DIR = Path(__file__).resolve().parent


class ConfigError(Exception):
    """Raised when config.json is missing or invalid."""


def load_checks(config_path=BASE_DIR / "config.json"):
    """Return a list of check objects. Relative paths follow the config file."""
    config_path = Path(config_path).resolve()
    try:
        with open(config_path, encoding="utf-8") as f:
            data = json.load(f)
        entries = data["checks"]
        checks = []
        for entry in entries:
            options = dict(entry)
            cls = Check.registry[options.pop("type")]
            path = Path(options.get("path", ".")).expanduser()
            options["path"] = config_path.parent / path
            checks.append(cls(**options))
        for site in data.get("sites", []):
            options = {"url": site} if isinstance(site, str) else dict(site)
            options.setdefault("timeout", data.get("timeout", 5))
            options.setdefault("slow_ms", data.get("slow_ms", 1500))
            checks.append(WebsiteCheck(**options))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ConfigError(f"Invalid config {config_path.name}: {error!r}") from error
    return checks
