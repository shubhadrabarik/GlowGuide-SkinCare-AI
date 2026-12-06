import pandas as pd

INPUT_FILE = "best_50_product_images_review.csv"
OUTPUT_FILE = "safe_product_images_review.csv"

df = pd.read_csv(INPUT_FILE)

# Remove low-confidence image matches
df = df[df["Match Score"] >= 15].copy()

# Remove suspicious general homepage/banner images
bad_terms = [
    "homepage",
    "banner",
    "collection",
    "gift set",
    "bundle"
]

df = df[
    ~df["image_title"].astype(str).str.lower().apply(
        lambda title: any(word in title for word in bad_terms)
    )
]

df["Review Status"] = "MANUAL CHECK REQUIRED"

df.to_csv(OUTPUT_FILE, index=False)

print("SAFER IMAGE REVIEW FILE CREATED!")
print("Remaining images:", len(df))
print("File:", OUTPUT_FILE)
print("Database NOT changed.")