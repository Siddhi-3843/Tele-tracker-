# src/export_dataset.py
import json
from src.db import init_db, fetch_labeled
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parents[1] / "data" / "labeled" / "labeled.jsonl"

def export_labeled(output_path=OUT_PATH):
    init_db()
    rows = fetch_labeled()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf8") as f:
        for r in rows:
            # r['raw'] is a JSON string in DB; ensure it's not double-encoded in export
            try:
                raw = json.loads(r.get("raw")) if r.get("raw") else None
            except Exception:
                raw = r.get("raw")
            out = {
                "id": r.get("id"),
                "message_id": r.get("message_id"),
                "text": r.get("text", ""),
                "label": r.get("label"),
                "source": r.get("chat_username"),
                "date": r.get("date"),
                "raw": raw
            }
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
    print("Exported", len(rows), "rows to", output_path)

if __name__ == "__main__":
    export_labeled()
