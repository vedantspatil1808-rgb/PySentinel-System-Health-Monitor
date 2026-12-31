"""Monitoring checks for PySentinel.

To add a check, subclass ``Check``, implement ``evaluate`` and reference the
class name in ``config.json``. No other code needs to change.
"""

import os
import shutil
import time
from pathlib import Path

OK, WARN, FAIL = "OK", "WARN", "FAIL"
BYTES_PER_MB = 1024 * 1024


class Check:
    """Base class. Every check returns {'name', 'status', 'detail'}."""

    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Check.registry[cls.__name__] = cls

    def __init__(self, name, path):
        self.name = name
        self.path = Path(path)

    def run(self):
        """Run the check, reporting errors as FAIL instead of crashing."""
        try:
            status, detail = self.evaluate()
        except OSError as error:
            status, detail = FAIL, f"{error.strerror or error}: {self.path}"
        return {"name": self.name, "status": status, "detail": detail}

    def evaluate(self):
        """Return a (status, detail) tuple."""
        raise NotImplementedError

    def iter_files(self):
        """Yield (path, stat) for every readable file under self.path."""
        if not self.path.is_dir():
            raise FileNotFoundError(2, "Folder not found")
        for root, _, files in os.walk(self.path):
            for filename in files:
                file_path = Path(root, filename)
                try:
                    if not file_path.is_symlink():
                        yield file_path, file_path.stat()
                except OSError:
                    continue  # file vanished or is locked


class DiskSpaceCheck(Check):
    """Free space on the drive that holds ``path``."""

    def __init__(self, name, path, min_free_percent, warn_free_percent):
        super().__init__(name, path)
        self.min_free_percent = min_free_percent
        self.warn_free_percent = warn_free_percent

    def evaluate(self):
        usage = shutil.disk_usage(self.path)
        free = usage.free / usage.total * 100
        if free < self.min_free_percent:
            status = FAIL
        elif free < self.warn_free_percent:
            status = WARN
        else:
            status = OK
        return status, f"{free:.1f}% free (minimum {self.min_free_percent}%)"


class FolderSizeCheck(Check):
    """Total size of a folder, including subfolders."""

    def __init__(self, name, path, max_folder_mb, warn_folder_mb):
        super().__init__(name, path)
        self.max_folder_mb = max_folder_mb
        self.warn_folder_mb = warn_folder_mb

    def evaluate(self):
        size = sum(info.st_size for _, info in self.iter_files()) / BYTES_PER_MB
        if size > self.max_folder_mb:
            status = FAIL
        elif size > self.warn_folder_mb:
            status = WARN
        else:
            status = OK
        return status, f"{size:.2f} MB used (limit {self.max_folder_mb} MB)"


class LargeFileCheck(Check):
    """Individual files that exceed a size threshold."""

    def __init__(self, name, path, max_file_mb, warn_file_mb):
        super().__init__(name, path)
        self.max_file_mb = max_file_mb
        self.warn_file_mb = warn_file_mb

    def evaluate(self):
        sizes = [(info.st_size / BYTES_PER_MB, path.name)
                 for path, info in self.iter_files()]
        largest, filename = max(sizes, default=(0, None))
        if filename is None:
            status = FAIL if self.max_file_mb < 0 else OK
            return status, "no files found"
        if largest > self.max_file_mb:
            status = FAIL
        elif largest > self.warn_file_mb:
            status = WARN
        else:
            status = OK
        return status, (f"largest: {filename} {largest:.2f} MB "
                        f"(limit {self.max_file_mb} MB)")


class FileAgeCheck(Check):
    """Warns when a backup folder has no recently modified files."""

    def __init__(self, name, path, max_age_days=7):
        super().__init__(name, path)
        self.max_age_days = max_age_days

    def evaluate(self):
        newest = max((info.st_mtime for _, info in self.iter_files()),
                     default=None)
        if newest is None:
            return WARN, "folder contains no files"
        age = max(0.0, (time.time() - newest) / 86400)
        status = WARN if age > self.max_age_days else OK
        return status, (f"newest file is {age:.1f} days old "
                        f"(limit {self.max_age_days})")
