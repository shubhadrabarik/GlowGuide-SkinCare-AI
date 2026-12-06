import os
import sqlite3
import requests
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
        "api_key": API_KEY,
        "gl": "in",
        "hl": "en"
    }

    response = requests.get(
        "https://serpapi.com/search.json",
        params=params,
        timeout=30
    )

    data = response.json()

    print(f"\nProduct: {brand} {name}")

    for result in data.get("organic_results", [])[:5]:
        title = result.get("title", "")
        link = result.get("link", "")

        print("Title:", title)
        print("Link:", link)

        results.append([
            product_id,
            name,
            brand,
            price,
            title,
            link
        ])

with open("india_link_candidates.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "id",
        "product_name",
        "brand",
        "price",
        "result_title",
        "candidate_link"
    ])

    writer.writerows(results)

conn.close()

print("\nIndia search completed!")
print("File created: india_link_candidates.csv")