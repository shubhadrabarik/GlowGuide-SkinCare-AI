import sqlite3

DB_PATH = "instance/skincare.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Fix missing product data safely
# Only update products where we have verified information.

updates = [
    {
        "id": 18,
        "buy_link": "https://www.cultbeauty.com/",
    },
]

for product in updates:
    cursor.execute("""
        UPDATE products
        SET buy_link = ?
        WHERE id = ?
    """, (product["buy_link"], product["id"]))

conn.commit()

print("Product data update completed.")

cursor.execute("""
    SELECT id, name, image_url, buy_link
    FROM products
    WHERE id IN (18, 23, 30, 41)
""")

for row in cursor.fetchall():
    print("-" * 60)
    print("ID:", row[0])
    print("Product:", row[1])
    print("Image:", row[2])
    print("Buy Link:", row[3])

conn.close()