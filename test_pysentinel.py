import json
import tempfile
import unittest
from pathlib import Path

from checks import DiskSpaceCheck, FileAgeCheck, FolderSizeCheck, LargeFileCheck
from config import load_checks
from history import failure_counts, load_history, save_run
from reports import write_csv, write_html
from system_checks import CpuCheck, MemoryCheck


class PySentinelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_impossible_thresholds_fail(self):
        checks = [DiskSpaceCheck("d", self.dir, 101, 101),
                  FolderSizeCheck("f", self.dir, -1, -1),
                  LargeFileCheck("l", self.dir, -1, -1)]
        for check in checks:
            result = check.run()
            self.assertEqual(set(result), {"name", "status", "detail"})
            self.assertEqual(result["status"], "FAIL")

    def test_missing_folder_fails(self):
        check = FolderSizeCheck("f", self.dir / "missing", 1, 1)
        self.assertEqual(check.run()["status"], "FAIL")

    def test_file_age(self):
        check = FileAgeCheck("a", self.dir)
        self.assertEqual(check.run()["status"], "WARN")
        (self.dir / "backup.txt").write_text("x")
        self.assertEqual(check.run()["status"], "OK")

    def test_history_is_capped_and_counted(self):
        path = self.dir / "history.json"
        for _ in range(55):
            save_run([{"name": "x", "status": "FAIL", "detail": ""}], path)
        runs = load_history(path)
        self.assertEqual(len(runs), 50)
        self.assertEqual(failure_counts(runs)["x"], 50)

    def test_config_changes_result(self):
        path = self.dir / "config.json"
        entry = {"type": "FolderSizeCheck", "name": "f", "path": ".",
                 "max_folder_mb": 10, "warn_folder_mb": 5}
        for limit, expected in ((10, "OK"), (-1, "FAIL")):
            entry.update(max_folder_mb=limit, warn_folder_mb=min(limit, 5))
            path.write_text(json.dumps({"checks": [entry]}))
            self.assertEqual(load_checks(path)[0].run()["status"], expected)

    def test_cpu_and_memory(self):
        for cls in (CpuCheck, MemoryCheck):
            self.assertEqual(cls("x", -1, -1).run()["status"], "FAIL")
            self.assertEqual(cls("x", 101, 101).run()["status"], "OK")

    def test_reports(self):
        runs = [{"timestamp": "t", "results": [
            {"name": "<x>", "status": "OK", "detail": "d"}]}]
        write_html(runs, self.dir / "r.html")
        write_csv(runs, self.dir / "r.csv")
        self.assertIn("&lt;x&gt;", (self.dir / "r.html").read_text())
        self.assertIn("<x>", (self.dir / "r.csv").read_text())


if __name__ == "__main__":
    unittest.main()
