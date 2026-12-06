
import sqlite3
import os

DB_PATH = os.path.join("instance", "skincare.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Check existing product columns
cursor.execute("PRAGMA table_info(products)")
existing_columns = [
    column[1] for column in cursor.fetchall()
]

# Add new product information fields safely
new_columns = {
    "category": "TEXT DEFAULT ''",
    "ingredients": "TEXT DEFAULT ''",
    "product_size": "TEXT DEFAULT ''",
    "market": "TEXT DEFAULT 'India'",
    "verified": "INTEGER DEFAULT 0",
    "product_key": "TEXT DEFAULT ''",
    "last_updated": "TEXT DEFAULT ''"
}

for column, definition in new_columns.items():
    if column not in existing_columns:
        cursor.execute(
            f"ALTER TABLE products ADD COLUMN {column} {definition}"
        )
        print(f"Added column: {column}")
    else:
        print(f"Already exists: {column}")

# Create retailer price comparison table
cursor.execute("""
CREATE TABLE IF NOT EXISTS retailer_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    retailer TEXT NOT NULL,
    listed_price REAL NOT NULL,
    product_url TEXT NOT NULL,
    availability TEXT DEFAULT 'Unknown',
    last_checked TEXT DEFAULT '',
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

conn.commit()

# Verify database changes
cursor.execute("PRAGMA table_info(products)")
print("\nUPDATED PRODUCT COLUMNS:")
for column in cursor.fetchall():
    print(column[1])

cursor.execute("""
SELECT name FROM sqlite_master
WHERE type='table' AND name='retailer_prices'
""")

print("\nRetailer price table:", cursor.fetchone())

conn.close()

print("\nGlowGuide database upgrade completed successfully!")
