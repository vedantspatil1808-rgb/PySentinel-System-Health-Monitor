import os
import shutil
from pathlib import Path
from datetime import datetime
from heapq import nlargest
from collections import Counter


# 1. Convert bytes into readable units
def human_size(num_bytes):
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if num_bytes < 1024:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024

    return f"{num_bytes:.2f} PB"


# 2. Safely scan files inside a folder
def walk_files(folder_path):
    def handle_error(error):
        pass

    for root, dirs, files in os.walk(
        folder_path, onerror=handle_error
    ):
        dirs.sort()
        files.sort()

        for filename in files:
            filepath = os.path.join(root, filename)

            try:
                size = os.path.getsize(filepath)
                yield size, filepath
            except (PermissionError, OSError):
                continue


# 3. Calculate disk usage
def disk_usage(folder_path):
    total, used, free = shutil.disk_usage(folder_path)

    return total, used, free


# 4. Calculate complete folder size
def folder_size(folder_path):
    total_size = 0

    for size, filepath in walk_files(folder_path):
        total_size += size

    return total_size


# 5. Find the largest N files
def largest_files(folder_path, n=5):
    files = walk_files(folder_path)

    return nlargest(n, files, key=lambda item: item[0])


# 6. Count files according to extension
def extension_counts(folder_path):
    counts = Counter()

    for size, filepath in walk_files(folder_path):
        extension = Path(filepath).suffix.lower()

        if not extension:
            extension = "[no extension]"

        counts[extension] += 1

    return counts


# 7. Generate system health report
def generate_report(folder_path):
    total, used, free = disk_usage(folder_path)

    folder_total = folder_size(folder_path)
    biggest = largest_files(folder_path, 5)
    extensions = extension_counts(folder_path)

    free_percent = (free / total * 100) if total else 0
    used_percent = (used / total * 100) if total else 0

    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    report = f"""
==================================================
              PYSENTINEL
          SYSTEM HEALTH REPORT
==================================================

Generated On : {now}
Scanned Path : {folder_path}

---------------- DISK INFORMATION ----------------

Total Space  : {human_size(total)}
Used Space   : {human_size(used)} ({used_percent:.2f}%)
Free Space   : {human_size(free)} ({free_percent:.2f}%)

---------------- FOLDER ANALYSIS -----------------

Total Folder Size : {human_size(folder_total)}

---------------- TOP 5 LARGEST FILES -------------

"""

    if biggest:
        for index, (size, filepath) in enumerate(biggest, 1):
            report += (
                f"{index}. {Path(filepath).name}\n"
                f"   Size: {human_size(size)}\n"
                f"   Path: {filepath}\n\n"
            )
    else:
        report += "No accessible files found.\n"

    report += "------------- FILE EXTENSION ANALYSIS ----------\n"

    if extensions:
        for extension, count in extensions.most_common():
            report += f"{extension:<18} : {count} files\n"
    else:
        report += "No files found.\n"

    report += "\n==================================================\n"

    return report, free_percent, folder_total


# 8. Save summary without deleting previous logs
def save_log(free_percent, folder_total):
    log_path = Path(__file__).resolve().parent / "health_log.txt"

    timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    summary = (
        f"{timestamp} | "
        f"Free Disk: {free_percent:.2f}% | "
        f"Folder Size: {human_size(folder_total)}\n"
    )

    with open(log_path, "a", encoding="utf-8") as file:
        file.write(summary)

    print(f"\n[OK] Log saved successfully: {log_path}")


# 9. Main application
def main():
    print("\n================================")
    print("       PYSENTINEL MONITOR")
    print("================================")

    folder = input(
        "\nEnter folder path (Enter for current folder): "
    ).strip()

    if not folder:
        folder = "."

    folder = os.path.abspath(os.path.expanduser(folder))

    if not os.path.isdir(folder):
        print("\n[ERROR] Invalid folder path.")
        print("Please enter an existing directory.")
        return

    try:
        print("\n[INFO] Scanning system... Please wait.")

        report, free_percent, folder_total = generate_report(folder)

        print(report)

        save_log(free_percent, folder_total)

        print("\n[SUCCESS] System health check completed.")

    except PermissionError:
        print("\n[ERROR] Permission denied while accessing the folder.")

    except OSError as error:
        print(f"\n[ERROR] System operation failed: {error}")


if __name__ == "__main__":
    main()