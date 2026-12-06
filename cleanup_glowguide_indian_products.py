import sqlite3
import shutil
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

DB = Path(__file__).resolve().parent / "instance" / "skincare.db"

def is_http_url(value):
    value = str(value or "").strip()
    if value.lower() in {"", "nan", "none", "null"}:
        return False
    try:
        parsed = urlparse(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False

if not DB.exists():
    raise SystemExit(f"Database not found: {DB}")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = DB.with_name(f"skincare_before_india_cleanup_{stamp}.db")
shutil.copy2(DB, backup)
print(f"Backup created: {backup}")

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
cols = {row["name"] for row in conn.execute("PRAGMA table_info(products)")}

required = {"id", "market", "image_url", "buy_link"}
if not required.issubset(cols):
    conn.close()
    raise SystemExit(f"Products table missing required columns: {required - cols}")

rows = conn.execute("SELECT id, market, image_url, buy_link FROM products").fetchall()
keep_ids = []
for row in rows:
    market = str(row["market"] or "").strip().lower()
    if market == "india" and is_http_url(row["image_url"]) and is_http_url(row["buy_link"]):
        keep_ids.append(row["id"])

before = len(rows)
if keep_ids:
    placeholders = ",".join("?" for _ in keep_ids)
    conn.execute(f"DELETE FROM products WHERE id NOT IN ({placeholders})", keep_ids)
else:
    conn.execute("DELETE FROM products")

conn.commit()
after = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
conn.close()

print(f"Products before cleanup: {before}")
print(f"Products kept (India + HTTP image + HTTP buy link): {after}")
print(f"Products removed: {before - after}")
print("Done. The original database is backed up. Check the website before doing anything else.")
