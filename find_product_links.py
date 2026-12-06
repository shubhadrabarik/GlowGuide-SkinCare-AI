import csv
from urllib.parse import quote_plus

input_file = "missing_product_links.csv"
output_file = "product_link_candidates.csv"

with open(input_file, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    products = list(reader)

with open(output_file, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)

    writer.writerow([
        "id",
        "name",
        "brand",
        "price",
        "amazon_search",
        "nykaa_search",
        "google_search"
    ])

    for product in products:
        search_name = product["brand"] + " " + product["name"]
        query = quote_plus(search_name)

        writer.writerow([
            product["id"],
            product["name"],
            product["brand"],
            product["price"],
            "https://www.amazon.in/s?k=" + query,
            "https://www.nykaa.com/search/result/?q=" + query,
            "https://www.google.com/search?q=" + query + "+buy+online"
        ])

print("Product link candidates created!")
print("Total products:", len(products))
print("Output file:", output_file)