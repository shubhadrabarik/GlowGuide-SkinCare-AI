import sqlite3

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT
    COUNT(*),
    SUM(CASE
        WHEN buy_link IS NOT NULL AND buy_link != ''
        THEN 1 ELSE 0
    END)
FROM products
""")

total, linked = cursor.fetchone()

print("TOTAL PRODUCTS:", total)
print("PRODUCTS WITH BUY LINKS:", linked)
print("PRODUCTS WITHOUT BUY LINKS:", total - linked)

conn.close()