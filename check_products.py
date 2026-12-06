
import sqlite3
import os

DB_PATH = os.path.join("instance", "skincare.db")

db = sqlite3.connect(DB_PATH)

total = db.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

print("TOTAL PRODUCTS IN DATABASE:", total)

print("\nLATEST 10 PRODUCTS:")

products = db.execute(
    "SELECT id, name, brand FROM products ORDER BY id DESC LIMIT 10"
).fetchall()

for p in products:
    print(p)

db.close()
