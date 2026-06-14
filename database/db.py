import sqlite3
import json
from datetime import datetime

DATABASE_PATH = "database.db"

def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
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
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO scans (scan_data, created_at) VALUES (?, ?)",
        (json.dumps(scan_data), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def get_latest_scan():
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute("SELECT scan_data, created_at FROM scans ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    data = json.loads(row[0])
    data["saved_at"] = row[1]
    return data
