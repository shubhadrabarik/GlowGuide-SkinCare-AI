
import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join("instance", "skincare.db")
CSV_PATH = os.path.join("data", "products.csv")

print("Reading product dataset...")

df = pd.read_csv(CSV_PATH)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Add extra columns if needed
c.execute("PRAGMA table_info(products)")
columns = [row[1] for row in c.fetchall()]

print("Existing database columns:", columns)

# Import products into existing database
# Avoid importing duplicate products
existing = c.execute("SELECT name, brand FROM products").fetchall()

existing_products = set(existing)

added = 0
skipped = 0

for _, row in df.iterrows():

    name = str(row["name"])
    brand = str(row["brand"])

    if (name, brand) in existing_products:
        skipped += 1
        continue

    c.execute("""
        INSERT INTO products
        (name, brand, price, concern, skin_type, description, image_url, buy_link)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        brand,
        int(row["price"]) if pd.notna(row["price"]) else 0,
        str(row["concerns"]),
        str(row["skin_type"]),
        str(row["description"]),
        str(row["image_url"]),
        str(row["buy_link"])
    ))

    added += 1

conn.commit()
conn.close()

print("Import completed!")
print("Added:", added)
print("Skipped duplicates:", skipped)