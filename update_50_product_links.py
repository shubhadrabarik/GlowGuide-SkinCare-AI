import pandas as pd
import sqlite3

CSV_FILE = "best_50_product_links_review.csv"
DB_FILE = "instance/skincare.db"

df = pd.read_csv(CSV_FILE)

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

updated = 0
skipped = 0

for _, row in df.iterrows():
    product_id = int(row["id"])
    link = str(row["candidate_link"]).strip()

    if not link.startswith("http"):
        skipped += 1
        continue

    cursor.execute(
        "UPDATE products SET buy_link = ? WHERE id = ?",
        (link, product_id)
    )

    if cursor.rowcount > 0:
        updated += 1
    else:
        skipped += 1

conn.commit()
conn.close()

print("Database link update completed!")
print("Products updated:", updated)
print("Products skipped:", skipped)