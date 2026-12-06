import sqlite3

DB_PATH = "instance/skincare.db"

concern_keywords = {
    "Acne": ["acne", "pimple", "blemish", "breakout"],
    "Dark Spots": ["dark spot", "pigmentation", "melasma", "spot corrector"],
    "Blackheads": ["blackhead", "pore", "comedone"],
    "Dryness": ["dry skin", "dryness", "hydrating", "moisture", "dehydrated"],
    "Dullness": ["dull", "brightening", "glow", "radiance"],
    "Oily Skin": ["oil control", "oily skin", "sebum", "mattifying"],
    "Sensitive Skin": ["sensitive", "soothing", "calming", "redness"],
    "Anti-Aging": ["wrinkle", "fine line", "anti-aging", "firming"]
}

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("SELECT id, name, description, concern FROM products")
products = cursor.fetchall()

updated = 0

for product_id, name, description, old_concern in products:
    text = f"{name or ''} {description or ''} {old_concern or ''}".lower()

    matched_concerns = []

    for concern, keywords in concern_keywords.items():
        if any(keyword in text for keyword in keywords):
            matched_concerns.append(concern)

    if matched_concerns:
        new_concern = ", ".join(matched_concerns)

        cursor.execute(
            "UPDATE products SET concern = ? WHERE id = ?",
            (new_concern, product_id)
        )

        updated += 1

conn.commit()
conn.close()

print("Product concern tagging completed!")
print("Products checked:", len(products))
print("Products tagged:", updated)