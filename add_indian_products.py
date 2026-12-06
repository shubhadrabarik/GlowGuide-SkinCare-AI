import sqlite3
import os
from indian_products import indian_products

DB_PATH = os.path.join("instance", "skincare.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

added = 0

for product in indian_products:
    cursor.execute("""
        INSERT INTO products (
            name, brand, price, concern, skin_type, description,
            image_url, buy_link, category, ingredients, product_size,
            market, verified, product_key, last_updated
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product["name"],
        product["brand"],
        product["price"],
        product["concern"],
        product["skin_type"],
        product["description"],
        product["image_url"],
        product["buy_link"],
        product["category"],
        product["ingredients"],
        product["product_size"],
        product["market"],
        product["verified"],
        product["brand"] + "_" + product["name"],
        "2026-12-05"
    ))

    added += 1

conn.commit()
conn.close()

print("Indian skincare products added:", added)
print("GlowGuide database updated successfully!")