import pandas as pd

INPUT_FILE = "safe_product_images_review.csv"
OUTPUT_FILE = "approved_image_candidates.csv"

df = pd.read_csv(INPUT_FILE)

wrong_ids = [23, 30, 41, 47]

df = df[~df["product_id"].isin(wrong_ids)]

df["Review Status"] = "REVIEWED - LIKELY MATCH"

df.to_csv(OUTPUT_FILE, index=False)

print("IMAGE REVIEW COMPLETED!")
print("Remaining products:", len(df))
print("Saved file:", OUTPUT_FILE)
print("Database NOT changed.")