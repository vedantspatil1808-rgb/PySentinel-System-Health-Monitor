"""Export run history as HTML and CSV."""

import csv
from html import escape

FIELDS = ["timestamp", "name", "status", "detail"]
COLOURS = {"OK": "#1a7f37", "WARN": "#9a6700", "FAIL": "#cf222e"}


def rows(runs):
    for run in reversed(runs):
        for result in run["results"]:
            yield {"timestamp": run["timestamp"], **result}


def write_csv(runs, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows(runs))


def write_html(runs, path):
    body = "".join(
        "<tr>" + "".join(
            f'<td style="color:{COLOURS[row[k]]};font-weight:bold">{row[k]}</td>'
            if k == "status" else f"<td>{escape(str(row[k]))}</td>"
            for k in FIELDS) + "</tr>"
        for row in rows(runs))
    head = "".join(f"<th>{k.title()}</th>" for k in FIELDS)
    with open(path, "w", encoding="utf-8") as f:
        f.write('<!doctype html><meta charset="utf-8"><title>PySentinel Report</title>'
                "<style>body{font-family:sans-serif}table{border-collapse:collapse}"
                "td,th{border:1px solid #ccc;padding:6px 12px;text-align:left}</style>"
                f"<h1>PySentinel Report</h1><table><tr>{head}</tr>{body}</table>")
