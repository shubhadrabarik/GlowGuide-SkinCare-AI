
import pandas as pd
import re
from urllib.parse import urlparse

INPUT_FILE = "india_50_link_candidates.csv"
OUTPUT_FILE = "review_50_product_links.csv"

df = pd.read_csv(INPUT_FILE)

# Clean text into useful words
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return set(text.split())

# Calculate product title match
def match_score(product_name, result_title, brand):
    product_words = clean_text(product_name)
    result_words = clean_text(result_title)
    brand_words = clean_text(brand)

    # Brand is useful, but don't let it dominate the score
    product_words = product_words - brand_words

    if not product_words:
        product_words = clean_text(product_name)

    common_words = product_words.intersection(result_words)

    return round(
        len(common_words) / len(product_words) * 100,
        2
    )

# Identify shopping retailer
def retailer_type(link):
    domain = urlparse(str(link)).netloc.lower()

    if "amazon.in" in domain:
        return "Amazon India"
    elif "nykaa.com" in domain:
        return "Nykaa"
    elif "ubuy.co.in" in domain:
        return "Ubuy India"
    elif "desertcart.in" in domain:
        return "Desertcart India"
    elif "myntra.com" in domain:
        return "Myntra"
    elif "algenist.com" in domain:
        return "Official Brand Website"
    else:
        return "Other Retailer"

# Filter obvious non-shopping pages
def link_type(title, link):
    title = str(title).lower()
    domain = urlparse(str(link)).netloc.lower()

    if any(x in domain for x in [
        "youtube.com",
        "youtu.be",
        "wordpress.com",
        "blogspot.com"
    ]):
        return "Non-Shopping Page"

    if any(x in title for x in [
        "review",
        "how to use",
        "tutorial",
        "blog"
    ]):
        return "Non-Shopping Page"

    if "algenist.com" in domain:
        if "/products/" in str(link):
            return "Official Brand Page"
        return "Non-Shopping Page"

    if any(x in domain for x in [
        "amazon.in",
        "nykaa.com",
        "ubuy.co.in",
        "desertcart.in",
        "myntra.com"
    ]):
        return "Product Page"

    return "Review Needed"

# Calculate score and page type
df["Match Score"] = df.apply(
    lambda row: match_score(
        row["product_name"],
        row["result_title"],
        row["brand"]
    ),
    axis=1
)

df["Retailer"] = df["candidate_link"].apply(retailer_type)

df["Link Type"] = df.apply(
    lambda row: link_type(
        row["result_title"],
        row["candidate_link"]
    ),
    axis=1
)

# Review status
def review_status(row):
    if row["Link Type"] == "Non-Shopping Page":
        return "Reject"

    if row["Match Score"] >= 70 and row["Link Type"] == "Product Page":
        return "Priority Review"

    if row["Match Score"] >= 70 and row["Link Type"] == "Official Brand Page":
        return "Check Availability"

    return "Manual Review"

df["Review Status"] = df.apply(review_status, axis=1)

# Sort best candidates first
df = df.sort_values(
    by="Match Score",
    ascending=False
)

# Save all scored results for inspection
df.to_csv(OUTPUT_FILE, index=False)

# Display only promising candidates
shortlist = df[df["Review Status"] == "Priority Review"]

print("Matching completed!")
print("Total candidates:", len(df))
print("Priority candidates:", len(shortlist))
print("Review file:", OUTPUT_FILE)

print("\nTOP CANDIDATES:")
print(
    shortlist[
        ["id", "product_name", "result_title",
         "Match Score", "Retailer", "candidate_link"]
    ].head(30).to_string(index=False)
)
