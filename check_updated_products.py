import sqlite3

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT id, name, image_url, buy_link
FROM products
WHERE id IN (11, 13, 14, 15, 16, 17, 18, 23, 30, 41)
ORDER BY id
""")

for row in cursor.fetchall():
    print("\n----------------------------")
    print("ID:", row[0])
    print("Product:", row[1])
    print("Image:", row[2])
    print("Buy Link:", row[3])

conn.close()