import sqlite3
from pathlib import Path
from textwrap import fill
import sys

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "teletrack.db"

def connect():
    if not DB_PATH.exists():
        print("DB not found at", DB_PATH)
        sys.exit(1)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def get_counts(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM messages")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM messages WHERE label IS NOT NULL")
    labeled = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM messages WHERE label IS NULL")
    unlabeled = cur.fetchone()[0]
    return total, labeled, unlabeled

def fetch_next_unlabeled(conn):
    cur = conn.cursor()
    cur.execute("SELECT id, message_id, text, date, chat_username FROM messages WHERE label IS NULL ORDER BY id ASC LIMIT 1")
    return cur.fetchone()

def update_label(conn, row_id, label):
    cur = conn.cursor()
    cur.execute("UPDATE messages SET label = ? WHERE id = ?", (label, row_id))
    conn.commit()

def main():
    conn = connect()
    print("Labeling CLI — enter: d = drug, b = benign, s = skip, q = quit")
    while True:
        total, labeled, unlabeled = get_counts(conn)
        print(f"\nTotal: {total} | Labeled: {labeled} | Unlabeled: {unlabeled}")
        row = fetch_next_unlabeled(conn)
        if not row:
            print("No more unlabeled messages. Exiting.")
            break
        row_id, msg_id, text, date, chat = row
        preview = (text or "").strip()
        if len(preview) > 600:
            preview = preview[:600] + " ... [truncated]"
        print("\n" + "="*80)
        print(f"DB id: {row_id} | msg id: {msg_id} | chat: {chat} | date: {date}")
        print("-"*80)
        print(fill(preview, width=100))
        print("-"*80)
        choice = input("Label (d/b/s/q) > ").strip().lower()
        if choice == "d":
            update_label(conn, row_id, "drug")
            print("Labeled as: drug")
        elif choice == "b":
            update_label(conn, row_id, "benign")
            print("Labeled as: benign")
        elif choice == "s":
            print("Skipped")
        elif choice == "q":
            break
        else:
            print("Unknown input")
    conn.close()

if __name__ == "__main__":
    main()
