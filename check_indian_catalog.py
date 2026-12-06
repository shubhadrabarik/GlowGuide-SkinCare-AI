import sqlite3

conn = sqlite3.connect("instance/skincare.db")
conn.row_factory = sqlite3.Row

products = conn.execute("""
    SELECT id, name, brand, price, skin_type,
           concern, buy_link, image_url, verified
    FROM products
    WHERE market = 'India'
""").fetchall()

print("\nINDIAN SKINCARE CATALOG")
print("=" * 50)

for p in products:
    print("\nID:", p["id"])
    print("Product:", p["name"])
    print("Brand:", p["brand"])
    print("Price:", p["price"])
    print("Skin Type:", p["skin_type"])
    print("Concern:", p["concern"])
    print("Buy Link:", p["buy_link"])
    print("Image:", p["image_url"])
    print("Verified:", p["verified"])

print("\nTOTAL INDIAN PRODUCTS:", len(products))

conn.close()