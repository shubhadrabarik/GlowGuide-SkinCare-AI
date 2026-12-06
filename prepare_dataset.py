
import pandas as pd
import os

# File paths
INPUT_FILE = os.path.join("data", "sephora_product_info.csv")
OUTPUT_FILE = os.path.join("data", "products.csv")

print("Loading Sephora dataset...")

# Read dataset
df = pd.read_csv(INPUT_FILE)

print("Total products:", len(df))

# Keep skincare products only
df = df[
    df["primary_category"].astype(str).str.contains(
        "Skincare", case=False, na=False
    )
]

# Remove products without names
df = df.dropna(subset=["product_name"])

# Remove duplicate products
df = df.drop_duplicates(subset=["product_id"])

# Prepare GlowGuide columns
products = pd.DataFrame()

products["product_id"] = df["product_id"]
products["name"] = df["product_name"]
products["brand"] = df["brand_name"]
products["category"] = df["secondary_category"]
products["price"] = (df["price_usd"] * 85).round(0)
products["skin_type"] = "All"
products["concerns"] = df["highlights"]
products["ingredients"] = df["ingredients"]
products["description"] = df["highlights"]
products["image_url"] = ""
products["buy_link"] = ""
products["retailer"] = "Sephora Dataset"
products["rating"] = df["rating"]

# Save prepared dataset
products.to_csv(OUTPUT_FILE, index=False)

print("Dataset prepared successfully!")
print("Skincare products:", len(products))
print("Saved to:", OUTPUT_FILE)
