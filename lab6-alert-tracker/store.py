"""Data store: one JSON file holding every item ever reported, plus a snapshot of each run.

Swap this file to change the store (CSV, SQLite) without touching the sources or the report.
For the value tracker, keep a list of values per key instead of first_seen/last_seen.
"""
import json
from pathlib import Path


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.data = {"last_run": None, "items": {}}
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    @property
    def last_run(self):
        return self.data.get("last_run")

    def known_keys(self):
        return frozenset(self.data["items"])

    def label(self, item):
        return "Previously reported" if item.key in self.data["items"] else "New"

    def record(self, items, run_stamp):
        for it in items:
            rec = self.data["items"].get(it.key)
            if rec is None:
                rec = it.to_dict()
                rec["first_seen"] = run_stamp
            else:
                rec.update({k: v for k, v in it.to_dict().items() if k != "date_retrieved"})
            rec["last_seen"] = run_stamp
            self.data["items"][it.key] = rec

    def save(self, run_stamp, snapshot):
        self.data["last_run"] = run_stamp
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        tmp.replace(self.path)
        runs = self.path.parent / "runs"
        runs.mkdir(exist_ok=True)
        (runs / f"{run_stamp.replace(':', '').replace('-', '')[:15]}.json").write_text(
            json.dumps(snapshot, indent=2), encoding="utf-8")
