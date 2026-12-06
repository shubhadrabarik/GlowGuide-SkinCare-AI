import sqlite3
import pandas as pd
from urllib.parse import urlparse

DB_FILE = "instance/skincare.db"

conn = sqlite3.connect(DB_FILE)

df = pd.read_sql_query("""
    SELECT id, name, brand, buy_link, image_url
    FROM products
""", conn)

conn.close()

print("TOTAL PRODUCTS:", len(df))

# Check missing links
missing_links = df[
    df["buy_link"].isna() |
    (df["buy_link"].astype(str).str.strip() == "") |
    (df["buy_link"].astype(str).str.lower() == "nan")
]

# Check suspicious links
suspicious_links = []

for _, row in df.iterrows():
    link = str(row["buy_link"]).strip().lower()

    if not link.startswith("http"):
        suspicious_links.append(row)

    elif any(x in link for x in [
        "amazon.in", "nykaa.com", "myntra.com"
    ]) and not any(x in link for x in [
        "/product", "/products", "/dp/", "/p/"
    ]):
        suspicious_links.append(row)

# Check missing images
missing_images = df[
    df["image_url"].isna() |
    (df["image_url"].astype(str).str.strip() == "") |
    (df["image_url"].astype(str).str.lower() == "nan")
]

missing_links.to_csv("missing_product_links.csv", index=False)
missing_images.to_csv("missing_product_images.csv", index=False)
pd.DataFrame(suspicious_links).to_csv(
    "suspicious_product_links.csv", index=False
)

print("PRODUCTS WITHOUT LINKS:", len(missing_links))
print("SUSPICIOUS LINKS:", len(suspicious_links))
print("PRODUCTS WITHOUT IMAGES:", len(missing_images))

print("\nReports created:")
print("missing_product_links.csv")
print("missing_product_images.csv")
print("suspicious_product_links.csv")
print("\nSAMPLE PRODUCTS WITH IMAGE URLS:")

conn = sqlite3.connect(DB_FILE)

samples = pd.read_sql_query("""
    SELECT id, name, image_url, buy_link
    FROM products
    WHERE image_url IS NOT NULL
    AND TRIM(image_url) != ''
    LIMIT 15
""", conn)

conn.close()

print(samples.to_string(index=False))