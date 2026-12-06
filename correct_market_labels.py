import sqlite3
import os

DB_PATH = os.path.join("instance", "skincare.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Mark imported products as international unless they are from our
# specifically added Indian starter brands.
cursor.execute("""
    UPDATE products
    SET market = 'International'
    WHERE brand NOT IN ('Minimalist', 'Dot & Key', 'Pond''s')
""")

# Keep the three starter products labeled as Indian.
cursor.execute("""
    UPDATE products
    SET market = 'India'
    WHERE brand IN ('Minimalist', 'Dot & Key', 'Pond''s')
""")

conn.commit()

cursor.execute("""
    SELECT market, COUNT(*)
    FROM products
    GROUP BY market
""")

print("PRODUCT MARKET LABELS")
for row in cursor.fetchall():
    print(row[0], ":", row[1])

conn.close()

print("Market labels corrected successfully!")