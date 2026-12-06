
import sqlite3

conn = sqlite3.connect("instance/skincare.db")

cursor = conn.cursor()

cursor.execute("""
    UPDATE products
    SET buy_link = ?
    WHERE brand LIKE '%Minimalist%'
    AND name LIKE '%Salicylic Acid%'
    AND name LIKE '%Face Serum%'
""", (
    "https://beminimalist.co/products/salicylic-acid-2"
    "?currency=INR"
    "&variant=44802356805793",
))

print("Matching products updated:", cursor.rowcount)

conn.commit()
conn.close()

print("Purchase link update completed!")
