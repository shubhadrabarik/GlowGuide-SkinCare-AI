import sqlite3
import csv

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT id, name, brand, price, skin_type, concern, buy_link
FROM products
WHERE buy_link IS NULL
   OR LOWER(TRIM(buy_link)) IN ('', 'nan', 'none', 'null')
   OR LOWER(TRIM(buy_link)) NOT LIKE 'http%'
""")

products = cursor.fetchall()

with open("missing_product_links.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "id",
        "name",
        "brand",
        "price",
        "skin_type",
        "concern",
        "current_link",
        "new_verified_link"
    ])

    for product in products:
        writer.writerow(list(product) + [""])

conn.close()

print("Export completed!")
print("Products needing links:", len(products))
print("File created: missing_product_links.csv")