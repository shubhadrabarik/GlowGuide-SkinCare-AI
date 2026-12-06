import sqlite3

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT id, name, brand, buy_link
FROM products
""")

products = cursor.fetchall()

generic_links = []
invalid_links = []
valid_format = 0

for product in products:
    product_id, name, brand, link = product

    if not link or str(link).strip().lower() in ["nan", "none", "null"]:
        invalid_links.append((product_id, name, brand, link))

    elif not str(link).startswith("http"):
        invalid_links.append((product_id, name, brand, link))

    elif any(x in str(link).lower() for x in [
        "google.com/search",
        "amazon.in/s?k=",
        "nykaa.com/search"
    ]):
        generic_links.append((product_id, name, brand, link))

    else:
        valid_format += 1

print("TOTAL PRODUCTS:", len(products))
print("LINKS WITH HTTP FORMAT:", valid_format)
print("MISSING OR INVALID LINKS:", len(invalid_links))
print("GENERIC SEARCH LINKS:", len(generic_links))

print("\nFIRST 20 GENERIC LINKS:")
for item in generic_links[:20]:
    print(item)

print("\nFIRST 20 INVALID LINKS:")
for item in invalid_links[:20]:
    print(item)

conn.close()