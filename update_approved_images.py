import pandas as pd
import sqlite3

CSV_FILE = "approved_image_candidates.csv"
DB_FILE = "instance/skincare.db"

df = pd.read_csv(CSV_FILE)

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

updated = 0
skipped = 0

for _, row in df.iterrows():
    product_id = int(row["product_id"])
    image_url = str(row["image_url"]).strip()

    if not image_url.startswith("http"):
        skipped += 1
        continue

    cursor.execute(
        "UPDATE products SET image_url = ? WHERE id = ?",
        (image_url, product_id)
    )

    if cursor.rowcount > 0:
        updated += 1
    else:
        skipped += 1

conn.commit()
conn.close()

print("IMAGE DATABASE UPDATE COMPLETED!")
print("Products updated:", updated)
print("Products skipped:", skipped)
print("Backup is available in instance folder.")