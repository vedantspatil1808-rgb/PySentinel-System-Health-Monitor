"""Tests for monitor.py. Run with: python -m unittest -v"""

import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

import monitor


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = self.temp.name
        os.mkdir(os.path.join(self.folder, "sub"))
        for name, size in (("a.txt", 10), ("b.JPG", 300),
                           (os.path.join("sub", "c.jpg"), 200)):
            with open(os.path.join(self.folder, name), "wb") as handle:
                handle.write(b"x" * size)
        self.log = os.path.join(self.folder, "log.txt")

    def tearDown(self):
        self.temp.cleanup()

    def run_main(self, *args):
        output = io.StringIO()
        with mock.patch.object(monitor, "LOG_FILE", self.log), \
                contextlib.redirect_stdout(output):
            code = monitor.main(list(args))
        return code, output.getvalue()

    def test_human_size(self):
        self.assertEqual(monitor.human_size(5242880), "5.0 MB")
        self.assertEqual(monitor.human_size(512), "0.5 KB")
        self.assertEqual(monitor.human_size(1048575), "1.0 MB")

    def test_folder_size_includes_subfolders(self):
        self.assertEqual(monitor.folder_size(self.folder), 510)

    def test_largest_files_are_sorted(self):
        sizes = [s for s, _ in monitor.largest_files(self.folder, 2)]
        self.assertEqual(sizes, [300, 200])

    def test_extensions_ignore_case(self):
        files = monitor.scan_folder(self.folder)[0]
        self.assertEqual(monitor.count_extensions(files)[".jpg"], 2)

    def test_ignored_folder_is_left_out(self):
        files = monitor.scan_folder(self.folder, {"sub"})[0]
        self.assertEqual(len(files), 2)

    def test_unreadable_file_is_counted_as_skipped(self):
        with mock.patch("os.path.getsize", side_effect=PermissionError):
            self.assertEqual(monitor.scan_folder(self.folder), ([], 3))

    def test_low_disk_warning(self):
        report = monitor.collect_report(self.folder, warn_below=101)
        self.assertIn("WARNING", monitor.format_report(report))

    def test_each_run_appends_one_log_line(self):
        for _ in range(2):
            self.assertEqual(self.run_main("--folder", self.folder)[0], 0)
        with open(self.log, encoding="utf-8") as handle:
            self.assertEqual(len(handle.readlines()), 2)

    def test_missing_folder_gives_friendly_message(self):
        code, text = self.run_main(
            "--folder", os.path.join(self.folder, "nope"))
        self.assertEqual(code, 1)
        self.assertIn("Sorry", text)
        self.assertFalse(os.path.exists(self.log))

    def test_prompt_repeats_until_folder_exists(self):
        answers = ["/no/such/folder", self.folder]
        with mock.patch("builtins.input", side_effect=answers), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(monitor.ask_folder(), self.folder)

    def test_json_export(self):
        target = os.path.join(self.folder, "report.json")
        self.run_main("--folder", self.folder, "--json", target)
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["file_count"], 3)


if __name__ == "__main__":
    unittest.main()
