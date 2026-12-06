import sqlite3
import os

DB_PATH = os.path.join("instance", "skincare.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("SELECT id, name FROM products")
products = cursor.fetchall()

updated = 0

for product_id, name in products:
    name_lower = name.lower()

    if any(word in name_lower for word in ["cleanser", "face wash", "cleansing balm"]):
        category = "Cleanser"
    elif any(word in name_lower for word in ["serum", "solution", "peptide"]):
        category = "Serum"
    elif any(word in name_lower for word in ["moisturizer", "moisturizing cream", "cream"]):
        category = "Moisturizer"
    elif any(word in name_lower for word in ["sunscreen", "spf"]):
        category = "Sunscreen"
    elif any(word in name_lower for word in ["mask", "masque"]):
        category = "Face Mask"
    elif any(word in name_lower for word in ["toner", "toning"]):
        category = "Toner"
    elif any(word in name_lower for word in ["eye cream", "eye serum", "eye balm"]):
        category = "Eye Care"
    else:
        category = "Other"

    cursor.execute(
        "UPDATE products SET category = ? WHERE id = ?",
        (category, product_id)
    )
    updated += 1

conn.commit()

cursor.execute("""
    SELECT category, COUNT(*)
    FROM products
    GROUP BY category
""")

print("PRODUCT CATEGORIES")
for row in cursor.fetchall():
    print(row[0], ":", row[1])

conn.close()

print("Products categorized:", updated)
print("Category update completed!")