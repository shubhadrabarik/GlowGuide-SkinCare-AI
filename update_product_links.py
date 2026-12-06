import sqlite3
import pandas as pd

DB_PATH = "instance/skincare.db"
CSV_PATH = "best_product_links_review.csv"

# Read shortlisted product links
df = pd.read_csv(CSV_PATH)

# Connect to database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

updated = 0
skipped = 0

for _, row in df.iterrows():

    product_id = int(row["id"])
    product_name = row["product_name"]
    link = row["candidate_link"]

    # Only accept valid HTTP links
    if not str(link).startswith("https://"):
        print("Skipped invalid link:", product_name)
        skipped += 1
        continue

    # Confirm product exists
    cursor.execute(
        "SELECT name FROM products WHERE id = ?",
        (product_id,)
    )

    result = cursor.fetchone()

    if not result:
        print("Product ID not found:", product_id)
        skipped += 1
        continue

    # Update only purchase link
    cursor.execute(
        "UPDATE products SET buy_link = ? WHERE id = ?",
        (link, product_id)
    )

    print("Updated:", product_name)
    updated += 1

conn.commit()
conn.close()

print("\nDatabase update completed!")
print("Products updated:", updated)
print("Products skipped:", skipped)