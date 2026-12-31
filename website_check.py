"""Website uptime check built on the existing Check base class."""

import time

import requests

from checks import FAIL, OK, WARN, Check


class WebsiteCheck(Check):
    """Sends a GET request and judges status code, speed and page content."""

    def __init__(self, url, timeout=5, slow_ms=1500, expected_word=None):
        super().__init__(url, ".")
        self.url = url
        self.timeout = timeout
        self.slow_ms = slow_ms
        self.expected_word = expected_word
        self.status_code = None
        self.response_ms = None

    def evaluate(self):
        self.status_code = self.response_ms = None
        start = time.perf_counter()
        try:
            response = requests.get(self.url, timeout=self.timeout,
                                    headers={"User-Agent": "PySentinel"})
        # Timeout comes first: ConnectTimeout is also a ConnectionError.
        except requests.exceptions.Timeout:
            return FAIL, f"timed out after {self.timeout}s"
        except requests.exceptions.ConnectionError:
            return FAIL, "connection failed (DNS, refused or no network)"
        except requests.exceptions.RequestException as error:
            return FAIL, f"request error: {type(error).__name__}"

        self.response_ms = round((time.perf_counter() - start) * 1000, 1)
        self.status_code = response.status_code

        if not 200 <= self.status_code < 300:
            return FAIL, f"bad status {self.status_code}"
        if (self.expected_word
                and self.expected_word.lower() not in response.text.lower()):
            return FAIL, f"expected word '{self.expected_word}' not found"
        detail = f"{self.status_code} in {self.response_ms:.0f} ms"
        if self.response_ms > self.slow_ms:
            return WARN, f"slow: {detail}"
        return OK, detail
