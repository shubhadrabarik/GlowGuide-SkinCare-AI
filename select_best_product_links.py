
import pandas as pd

# Read the reviewed candidate results
df = pd.read_csv("review_product_links.csv")

# Keep only likely shopping product pages
df = df[
    (df["Link Type"] == "Product Page") &
    (df["Match Score"] >= 70)
].copy()

# Sort highest matching scores first
df = df.sort_values(
    by="Match Score",
    ascending=False
)

# Select the best candidate for each product ID
best_links = df.drop_duplicates(
    subset=["id"],
    keep="first"
)

# Keep useful columns only
best_links = best_links[[
    "id",
    "product_name",
    "brand",
    "price",
    "result_title",
    "candidate_link",
    "Match Score",
    "Retailer",
    "Review Status"
]]

# Save the shortlist
best_links.to_csv(
    "best_product_links_review.csv",
    index=False
)

print("Best product link shortlist created!")
print("Products with candidate links:", len(best_links))
print("File: best_product_links_review.csv")

print(best_links.to_string(index=False))
