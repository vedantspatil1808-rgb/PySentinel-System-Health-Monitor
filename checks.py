"""System and website checks. Every check returns a CheckResult and never crashes."""

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

import psutil
import requests

OK, WARN, FAIL = "OK", "WARN", "FAIL"


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str
    status_code: int | None = None
    response_ms: float | None = None
    time: str = field(
        default_factory=lambda: datetime.now().astimezone().isoformat(timespec="seconds")
    )


class Check(ABC):
    @abstractmethod
    def run(self) -> CheckResult:
        """Run the check once."""


class SystemCheck(Check):
    """Compares a usage percentage against warn and fail thresholds."""

    def __init__(self, name, reader, warn, fail):
        self.name, self.reader, self.warn, self.fail = name, reader, warn, fail

    def run(self) -> CheckResult:
        try:
            value = self.reader()
        except (OSError, psutil.Error) as exc:
            return CheckResult(self.name, FAIL, f"Could not read: {exc}")
        status = FAIL if value >= self.fail else WARN if value >= self.warn else OK
        return CheckResult(self.name, status, f"{value:.1f}% used")


def system_checks(thresholds: dict, disk_path: str) -> list[Check]:
    readers = {
        "cpu": lambda: psutil.cpu_percent(interval=0.5),
        "memory": lambda: psutil.virtual_memory().percent,
        "disk": lambda: psutil.disk_usage(disk_path).percent,
    }
    return [
        SystemCheck(name, reader, thresholds[name]["warn"], thresholds[name]["fail"])
        for name, reader in readers.items()
    ]


class WebsiteCheck(Check):
    def __init__(self, url, timeout=5.0, slow_ms=1500.0, expected_word=None):
        self.url = url
        self.timeout = timeout
        self.slow_ms = slow_ms
        self.expected_word = expected_word

    def run(self) -> CheckResult:
        start = time.perf_counter()
        try:
            response = requests.get(
                self.url,
                timeout=self.timeout,
                headers={"User-Agent": "PySentinel/0.3"},
            )
        # Timeout comes first: ConnectTimeout is also a ConnectionError.
        except requests.exceptions.Timeout:
            return self._failed(f"Timed out after {self.timeout:g}s")
        except requests.exceptions.ConnectionError:
            return self._failed("Connection failed (DNS, refused or no network)")
        except requests.exceptions.RequestException as exc:
            return self._failed(f"Request error: {type(exc).__name__}")

        elapsed = round((time.perf_counter() - start) * 1000, 1)
        code = response.status_code

        if not 200 <= code < 300:
            status, detail = FAIL, f"Bad status {code} {response.reason}"
        elif self.expected_word and self.expected_word.lower() not in response.text.lower():
            status, detail = FAIL, f"Expected word '{self.expected_word}' not found"
        elif elapsed > self.slow_ms:
            status, detail = WARN, f"Slow response ({elapsed:.0f} ms)"
        else:
            status, detail = OK, f"{code} in {elapsed:.0f} ms"
        return CheckResult(self.url, status, detail, code, elapsed)

    def _failed(self, reason: str) -> CheckResult:
        return CheckResult(self.url, FAIL, reason)
