import sqlite3
from pathlib import Path

db = Path("data/teletrack.db")
if not db.exists():
    print("DB not found:", db)
    raise SystemExit(1)

conn = sqlite3.connect(str(db))
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM messages")
total = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM messages WHERE label IS NOT NULL")
labeled = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM messages WHERE label IS NULL")
unlabeled = cur.fetchone()[0]

print(f"Total messages: {total}")
print(f"Labeled: {labeled}")
print(f"Unlabeled: {unlabeled}")
print("="*80)
print("5 latest messages (id, message_id, date, text snippet):")

cur.execute("SELECT id, message_id, date, substr(text,1,200) as text_snip FROM messages ORDER BY id DESC LIMIT 5")
rows = cur.fetchall()
for r in rows:
    print(r)
conn.close()
