import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

from uptime import append_uptime, uptime_report
from website_check import WebsiteCheck


def reply(code=200, text="Example"):
    return mock.Mock(status_code=code, text=text)


class WebsiteTests(unittest.TestCase):
    def status(self, check, **patch):
        with mock.patch("requests.get", **patch):
            return check.run()["status"]

    def test_status_codes(self):
        for code, expected in ((200, "OK"), (404, "FAIL"), (500, "FAIL")):
            check = WebsiteCheck("https://a.test")
            self.assertEqual(self.status(check, return_value=reply(code)), expected)

    def test_network_errors_do_not_crash(self):
        for error in (requests.exceptions.Timeout,
                      requests.exceptions.ConnectionError,
                      requests.exceptions.TooManyRedirects):
            check = WebsiteCheck("https://a.test")
            self.assertEqual(self.status(check, side_effect=error), "FAIL")

    def test_missing_word_fails(self):
        check = WebsiteCheck("https://a.test", expected_word="Python")
        self.assertEqual(self.status(check, return_value=reply()), "FAIL")

    def test_slow_site_warns(self):
        check = WebsiteCheck("https://a.test", slow_ms=-1)
        self.assertEqual(self.status(check, return_value=reply()), "WARN")

    def test_report_matches_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "uptime.csv"
            check = WebsiteCheck("https://a.test")
            for status in ("OK", "WARN", "FAIL"):
                append_uptime(check, status, path)
            site = uptime_report(path)["https://a.test"]
        self.assertEqual(site["checks"], 3)
        self.assertAlmostEqual(site["uptime"], 200 / 3)
        self.assertIsNone(site["avg_ms"])


if __name__ == "__main__":
    unittest.main()
