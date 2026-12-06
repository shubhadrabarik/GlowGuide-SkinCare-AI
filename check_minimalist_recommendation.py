import sqlite3

conn = sqlite3.connect("instance/skincare.db")
conn.row_factory = sqlite3.Row

products = conn.execute("""
    SELECT id, name, brand, price, skin_type, concern, buy_link
    FROM products
    WHERE brand LIKE '%Minimalist%'
      AND name LIKE '%Salicylic%'
""").fetchall()

for p in products:
    print("\nName:", p["name"])
    print("Brand:", p["brand"])
    print("Price:", p["price"])
    print("Skin Type:", p["skin_type"])
    print("Concern:", p["concern"])
    print("Buy Link:", p["buy_link"])

conn.close()
print("Buy Link:", p["buy_link"])
print("URL Type:", type(p["buy_link"]))