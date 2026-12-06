
import sqlite3
import csv
import os
import requests
import time
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SERPAPI_KEY")

DB_PATH = "instance/skincare.db"
OUTPUT_CSV = "review_50_product_images.csv"

if not API_KEY:
    print("ERROR: SERPAPI_KEY not found in .env")
    exit()

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Find 50 products that do not have a valid image URL
cursor.execute("""
    SELECT id, name, brand
    FROM products
    WHERE image_url IS NULL
       OR TRIM(image_url) = ''
       OR LOWER(TRIM(image_url)) = 'nan'
    LIMIT 50
""")

products = cursor.fetchall()

if not products:
    print("No products with missing images found.")
    conn.close()
    exit()

print(f"Products to search: {len(products)}")

rows = []

for product_id, name, brand in products:
    brand = brand or ""
    query = f"{brand} {name} skincare product packaging"

    print(f"Searching: {query}")

    try:
        response = requests.get(
            "https://serpapi.com/search",
            params={
                "engine": "google_images",
                "q": query,
                "api_key": API_KEY,
                "gl": "in",
                "hl": "en"
            },
            timeout=30
        )

        data = response.json()

        if "error" in data:
            print("API Error:", data["error"])
            break

        images = data.get("images_results", [])

        for image in images[:5]:
            rows.append([
                product_id,
                name,
                brand,
                query,
                image.get("title", ""),
                image.get("source", ""),
                image.get("original", ""),
                image.get("thumbnail", ""),
                image.get("link", "")
            ])

        time.sleep(1)

    except Exception as e:
        print(f"Error searching product {name}: {e}")

with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "product_id",
        "product_name",
        "brand",
        "search_query",
        "image_title",
        "image_source",
        "image_url",
        "thumbnail_url",
        "source_page"
    ])

    writer.writerows(rows)

conn.close()

print("\nIMAGE SEARCH COMPLETED!")
print(f"Products searched: {len(products)}")
print(f"Image candidates found: {len(rows)}")
print(f"CSV created: {OUTPUT_CSV}")
print("Database has NOT been changed.")
