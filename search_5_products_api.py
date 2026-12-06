import sqlite3
import requests
import os
import csv
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SERPAPI_KEY")

conn = sqlite3.connect("instance/skincare.db")
cursor = conn.cursor()

cursor.execute("""
SELECT id, name, brand, price
FROM products
WHERE buy_link IS NULL
OR LOWER(TRIM(buy_link)) IN ('', 'nan', 'none', 'null')
OR LOWER(TRIM(buy_link)) NOT LIKE 'http%'
LIMIT 5
""")

products = cursor.fetchall()
results = []

for product in products:

    product_id, name, brand, price = product

    query = f"{brand} {name} buy online India"

    params = {
        "engine": "google",
        "q": query,
        "api_key": API_KEY
    }

    response = requests.get(
        "https://serpapi.com/search.json",
        params=params,
        timeout=30
    )

    data = response.json()

    candidates = []

    for result in data.get("organic_results", [])[:5]:

        title = result.get("title", "")
        link = result.get("link", "")

        if link.startswith("https://"):
            candidates.append({
                "title": title,
                "link": link
            })

    results.append({
        "id": product_id,
        "name": name,
        "brand": brand,
        "price": price,
        "candidates": candidates
    })

    print(f"\nProduct: {brand} {name}")

    for candidate in candidates[:3]:
        print("Title:", candidate["title"])
        print("Link:", candidate["link"])

conn.close()

with open("api_product_candidates.csv", "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.writer(file)

    writer.writerow([
        "id",
        "name",
        "brand",
        "price",
        "result_title",
        "candidate_link"
    ])

    for product in results:

        for candidate in product["candidates"]:

            writer.writerow([
                product["id"],
                product["name"],
                product["brand"],
                product["price"],
                candidate["title"],
                candidate["link"]
            ])

print("\nSearch completed!")
print("File created: api_product_candidates.csv")