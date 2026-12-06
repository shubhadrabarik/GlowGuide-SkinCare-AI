
import sqlite3
import requests
import pandas as pd
import os
import time
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SERPAPI_KEY")
DB_PATH = "instance/skincare.db"
OUTPUT_FILE = "india_50_link_candidates.csv"

if not API_KEY:
    print("SerpAPI key not found in .env file!")
    exit()

conn = sqlite3.connect(DB_PATH)

# Find products without valid purchase links
products = pd.read_sql_query("""
    SELECT id, name, brand, price
    FROM products
    WHERE buy_link IS NULL
       OR buy_link = ''
       OR buy_link = 'nan'
       OR buy_link NOT LIKE 'http%'
    LIMIT 50
""", conn)

conn.close()

print("Products selected for searching:", len(products))

results = []

for index, row in products.iterrows():

    product_name = row["name"]
    brand = row["brand"]

    query = f"{brand} {product_name} buy online India"

    print(f"\nSearching {index + 1}/{len(products)}: {product_name}")

    params = {
        "engine": "google",
        "q": query,
        "location": "India",
        "gl": "in",
        "hl": "en",
        "api_key": API_KEY
    }

    try:
        response = requests.get(
            "https://serpapi.com/search.json",
            params=params,
            timeout=30
        )

        data = response.json()

        if "error" in data:
            print("API error:", data["error"])
            continue

        organic_results = data.get("organic_results", [])

        for result in organic_results[:5]:

            results.append({
                "id": row["id"],
                "product_name": product_name,
                "brand": brand,
                "price": row["price"],
                "result_title": result.get("title", ""),
                "candidate_link": result.get("link", ""),
                "search_query": query
            })

    except Exception as e:
        print("Search failed:", e)

    # Small delay between API requests
    time.sleep(1)

# Save candidates
df = pd.DataFrame(results)

df.to_csv(OUTPUT_FILE, index=False)

print("\nSearch completed!")
print("Candidate results found:", len(df))
print("Saved to:", OUTPUT_FILE)
