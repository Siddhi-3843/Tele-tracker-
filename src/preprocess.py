# src/preprocess.py
import re
import json
from pathlib import Path

SLANG_FILE = Path(__file__).resolve().parents[1] / "data" / "slang_map.json"
if SLANG_FILE.exists():
    with open(SLANG_FILE, "r", encoding="utf8") as f:
        SLANG = json.load(f)
else:
    SLANG = {}

phone_re = re.compile(r'(\+?\d[\d\-\s]{5,}\d)')
url_re = re.compile(r'(https?://\S+|t\.me/\S+)')

def normalize_text(s: str) -> str:
    if not s:
        return ""
    s = s.lower()
    s = url_re.sub(" <URL> ", s)
    s = phone_re.sub(" <PHONE> ", s)
    for k, v in SLANG.items():
        s = s.replace(k, v)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

if __name__ == "__main__":
    sample = "Selling MDMA pills cheap. Contact +1 555-321-9999 or t.me/dealer"
    print(normalize_text(sample))
