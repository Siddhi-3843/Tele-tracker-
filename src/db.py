# src/db.py
import sqlite3
import json
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, date

BASE_DIR = Path(__file__).resolve().parents[1]  # teletrack/
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "teletrack.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id INTEGER,
    chat_id INTEGER,
    chat_username TEXT,
    sender_id INTEGER,
    text TEXT,
    date TEXT,
    raw TEXT,
    label TEXT
);
CREATE INDEX IF NOT EXISTS idx_message_id ON messages(message_id);
CREATE INDEX IF NOT EXISTS idx_label ON messages(label);
"""

def _json_serializer(obj):
    """
    Helper for json.dumps default= to make non-JSON types serializable.
    - datetime/date -> ISO string
    - bytes/bytearray -> base64-like string (decoded where possible)
    - set -> list
    - others -> str(obj)
    """
    # datetimes -> ISO format
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    # bytes -> try decode as utf-8, else fallback to repr
    if isinstance(obj, (bytes, bytearray)):
        try:
            return obj.decode("utf-8")
        except Exception:
            return repr(obj)
    # sets -> lists
    if isinstance(obj, set):
        return list(obj)
    # fallback
    return str(obj)

def get_conn():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    # Return rows as dict-like
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(CREATE_TABLE_SQL)
    conn.commit()
    conn.close()

def insert_message(message_id: int,
                   chat_id: Optional[int],
                   chat_username: Optional[str],
                   sender_id: Optional[int],
                   text: Optional[str],
                   date: Optional[str],
                   raw: Dict[str, Any]):
    """
    Insert a message into SQLite. 'raw' may contain datetimes or bytes;
    we serialize it using json.dumps with a robust default serializer.
    """
    conn = get_conn()
    cur = conn.cursor()
    try:
        raw_json = json.dumps(raw, ensure_ascii=False, default=_json_serializer)
    except Exception as e:
        # Last-resort: stringify the entire raw object
        raw_json = json.dumps({"repr": str(raw)}, ensure_ascii=False)
    cur.execute("""
        INSERT INTO messages (message_id, chat_id, chat_username, sender_id, text, date, raw)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (message_id, chat_id, chat_username, sender_id, text, date, raw_json))
    conn.commit()
    conn.close()

def update_label(row_id: int, label: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE messages SET label = ? WHERE id = ?", (label, row_id))
    conn.commit()
    conn.close()

def fetch_labeled():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM messages WHERE label IS NOT NULL")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

if __name__ == "__main__":
    init_db()
    print("Initialized DB at:", DB_PATH)
