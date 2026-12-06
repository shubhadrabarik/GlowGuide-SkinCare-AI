import csv
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
import time

input_file = "missing_product_links.csv"
output_file = "searched_product_links.csv"

headers = {
    "User-Agent": "Mozilla/5.0"
}

with open(input_file, "r", encoding="utf-8-sig") as file:
    products = list(csv.DictReader(file))

results = []

for index, product in enumerate(products[:5], start=1):

    name = product["name"]
    brand = product["brand"]

    query = quote_plus(brand + " " + name + " buy online")

    search_url = "https://www.google.com/search?q=" + query

    try:
        response = requests.get(
            search_url,
            headers=headers,
            timeout=15
        )

        soup = BeautifulSoup(response.text, "html.parser")

        links = []

        for a in soup.find_all("a", href=True):

            link = a["href"]

            if link.startswith("https://") or link.startswith("http://"):

                if any(site in link.lower() for site in [
                    "amazon.in",
                    "nykaa.com",
                    "myntra.com",
                    "flipkart.com",
                    "beminimalist.co",
                    "dotandkey.com",
                    "mamaearth.in"
                ]):

                    links.append(link)

        results.append({
            "id": product["id"],
            "name": name,
            "brand": brand,
            "candidate_link": links[0] if links else "",
            "status": "Candidate found" if links else "Not found"
        })

    except Exception as e:

        results.append({
            "id": product["id"],
            "name": name,
            "brand": brand,
            "candidate_link": "",
            "status": "Search error"
        })

    print(f"Processed {index}/{len(products)}")

    time.sleep(1)

with open(output_file, "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id",
            "name",
            "brand",
            "candidate_link",
            "status"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print("\nSearch completed!")
print("Output file:", output_file)