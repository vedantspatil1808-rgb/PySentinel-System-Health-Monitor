"""Week 4 tests. No test here uses the real network."""

from unittest.mock import patch

import requests

from uptime import append_uptime, uptime_report
from watch import AlertTracker, write_status
from website_check import WebsiteCheck


def result(status):
    return {"name": "site", "status": status, "detail": "d"}


def test_threshold_needs_two_failures(tmp_path):
    tracker = AlertTracker(log_path=tmp_path / "a.log")
    assert tracker.update(result("FAIL")) is None
    assert "ALERT" in tracker.update(result("FAIL"))
    assert tracker.update(result("FAIL")) is None  # no repeat alert


def test_counter_resets_and_recovery_is_logged(tmp_path):
    log = tmp_path / "a.log"
    tracker = AlertTracker(log_path=log)
    tracker.update(result("FAIL"))
    tracker.update(result("FAIL"))
    assert "RECOVERED" in tracker.update(result("OK"))
    assert tracker.fail_counts["site"] == 0
    assert "ALERT" in log.read_text(encoding="utf-8")


def test_uptime_maths(tmp_path):
    path = tmp_path / "uptime.csv"
    check = WebsiteCheck("https://a.test")
    for status in ("OK", "OK", "OK", "FAIL"):
        append_uptime(check, status, path)
    assert uptime_report(path)["https://a.test"]["uptime"] == 75


@patch("website_check.requests.get", side_effect=requests.exceptions.ConnectionError)
def test_website_failure(fake_get):
    assert WebsiteCheck("https://a.test").run()["status"] == "FAIL"
    fake_get.assert_called_once()


def test_status_page_escapes_html(tmp_path):
    page = tmp_path / "status.html"
    write_status([{"name": "<x>", "status": "OK", "detail": "d"}], page)
    text = page.read_text(encoding="utf-8")
    assert "&lt;x&gt;" in text and 'http-equiv="refresh"' in text
