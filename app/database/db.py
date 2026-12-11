"""Persistência local das execuções em SQLite."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parents[2] / "reports" / "qa_history.sqlite3"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS test_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
            category TEXT NOT NULL, name TEXT NOT NULL, method TEXT, url TEXT,
            status_code INTEGER, elapsed_ms REAL, result TEXT NOT NULL, details TEXT NOT NULL
        )""")

def save_run(category, name, result, details, method=None, url=None, status_code=None, elapsed_ms=None):
    created = datetime.now().astimezone().isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO test_runs(created_at,category,name,method,url,status_code,elapsed_ms,result,details) VALUES(?,?,?,?,?,?,?,?,?)",
            (created, category, name, method, url, status_code, elapsed_ms, result, json.dumps(details, ensure_ascii=False, default=str))
        )
        return cur.lastrowid

def list_runs(limit=100):
    with connect() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM test_runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]

def summary():
    with connect() as conn:
        row = conn.execute("SELECT COUNT(*) total, SUM(result='PASS') passed, SUM(result='FAIL') failed FROM test_runs").fetchone()
    total, passed, failed = row["total"] or 0, row["passed"] or 0, row["failed"] or 0
    return {"total": total, "passed": passed, "failed": failed, "rate": round(passed / total * 100, 1) if total else 0}
