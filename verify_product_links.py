import sqlite3

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT id, name, brand, buy_link
    FROM products
    WHERE id BETWEEN 11 AND 15
""")

rows = cursor.fetchall()

print("\nUPDATED PRODUCT LINKS\n")

for row in rows:
    print("ID:", row[0])
    print("Product:", row[1])
    print("Brand:", row[2])
    print("Buy Link:", row[3])
    print("-" * 70)

conn.close()