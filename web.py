"""Stretch goal: serve status.html with Flask. Run: python web.py"""

from flask import Flask

from watch import STATUS_FILE

app = Flask(__name__)


@app.get("/")
def status():
    if not STATUS_FILE.exists():
        return "No data yet. Run: python main.py watch", 503
    return STATUS_FILE.read_text(encoding="utf-8")


if __name__ == "__main__":
    app.run()
