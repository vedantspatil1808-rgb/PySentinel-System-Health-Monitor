"""CPU and memory checks for Windows and Linux (standard library only)."""

import ctypes
import os
import time

from checks import FAIL, OK, WARN, Check


def _status(used, warn, limit):
    if used > limit:
        return FAIL
    return WARN if used > warn else OK


def memory_used_percent():
    if os.name == "nt":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (f"value{i}", ctypes.c_ulonglong) for i in range(7)]

        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise ctypes.WinError()
        return float(status.load)
    with open("/proc/meminfo") as f:
        info = {line.split(":")[0]: int(line.split()[1]) for line in f}
    return 100 * (1 - info["MemAvailable"] / info["MemTotal"])


def _cpu_times():
    """Return (idle, total) processor time counters."""
    if os.name == "nt":
        idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
        if not ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            raise ctypes.WinError()
        return idle.value, kernel.value + user.value  # kernel includes idle
    with open("/proc/stat") as f:
        values = [int(v) for v in f.readline().split()[1:9]]
    return values[3] + values[4], sum(values)


def cpu_used_percent(interval=0.5):
    idle1, total1 = _cpu_times()
    time.sleep(interval)
    idle2, total2 = _cpu_times()
    total = total2 - total1
    return 100 * (1 - (idle2 - idle1) / total) if total else 0.0


class UsageCheck(Check):
    """Shared logic for percentage-based checks."""

    def __init__(self, name, max_percent, warn_percent, path="."):
        super().__init__(name, path)
        self.max_percent = max_percent
        self.warn_percent = warn_percent

    def read(self):
        raise NotImplementedError

    def evaluate(self):
        used = self.read()
        return (_status(used, self.warn_percent, self.max_percent),
                f"{used:.1f}% used (limit {self.max_percent}%)")


class MemoryCheck(UsageCheck):
    def read(self):
        return memory_used_percent()


class CpuCheck(UsageCheck):
    def read(self):
        return cpu_used_percent()
