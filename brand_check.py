import sqlite3

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT brand, COUNT(*)
FROM products
WHERE image_url LIKE 'http%'
AND buy_link LIKE 'http%'
GROUP BY brand
ORDER BY COUNT(*) DESC
""")

print("\nPRODUCTS WITH BOTH IMAGE AND BUY LINKS:\n")

for brand, count in cursor.fetchall():
    print(brand, ":", count)

conn.close()