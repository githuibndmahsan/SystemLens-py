import sqlite3
import json
import os
import tempfile
from datetime import datetime


def is_serverless():
    return (
        os.environ.get("VERCEL") == "1"
        or os.getcwd().startswith("/var/task")
        or os.environ.get("AWS_LAMBDA_FUNCTION_NAME") is not None
    )


if is_serverless():
    DB_DIR = os.path.join(tempfile.gettempdir(), "systemlens")
    os.makedirs(DB_DIR, exist_ok=True)
    DATABASE_PATH = os.path.join(DB_DIR, "database.db")
else:
    DATABASE_PATH = "database.db"


def get_connection():
    db_dir = os.path.dirname(DATABASE_PATH)

    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    return sqlite3.connect(DATABASE_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_data TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_scan(scan_data):
    init_db()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO scans (scan_data, created_at) VALUES (?, ?)",
        (json.dumps(scan_data), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


def get_latest_scan():
    init_db()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT scan_data, created_at FROM scans ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    data = json.loads(row[0])
    data["saved_at"] = row[1]
    return data
