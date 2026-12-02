"""Lab 6 run snapshots, with SQLite serialization for value history and approvals."""

import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


def save_json(path, body):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    staged = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    staged.write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(staged, path)


@contextmanager
def transaction(runtime):
    runtime = Path(runtime)
    runtime.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(runtime / "history.sqlite3", timeout=60)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        conn.execute("BEGIN IMMEDIATE")
        record = conn.execute("SELECT body FROM state WHERE id=1").fetchone()
        state = json.loads(record[0]) if record else {
            "history": {}, "active": {}, "notices": {}, "runs": {}, "audit": [], "reply_ids": [],
        }
        yield state
        conn.execute("INSERT OR REPLACE INTO state (id, body) VALUES (1, ?)", (json.dumps(state),))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def audit(state, now, status, **details):
    action = {"at": now.isoformat(), "status": status, **details}
    state["audit"].append(action)
    return action
