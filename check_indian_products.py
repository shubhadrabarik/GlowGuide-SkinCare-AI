import sqlite3
import os

DB_PATH = os.path.join("instance", "skincare.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
    SELECT name, brand, price, category, market, verified
    FROM products
    WHERE market = 'India'
""")

products = cursor.fetchall()

print("Indian market products found:", len(products))
print("-" * 60)

for product in products:
    print("Name:", product[0])
    print("Brand:", product[1])
    print("Price: ₹", product[2])
    print("Category:", product[3])
    print("Market:", product[4])
    print("Verified:", product[5])
    print("-" * 60)

conn.close()