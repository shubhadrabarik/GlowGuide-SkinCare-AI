
import pandas as pd
import re
from urllib.parse import urlparse

# Read existing search results
df = pd.read_csv("india_link_candidates.csv")

# Clean product names for matching
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return set(text.split())

# Calculate product title similarity
def match_score(product_name, result_title):
    product_words = clean_text(product_name)
    result_words = clean_text(result_title)

    if not product_words:
        return 0

    common_words = product_words.intersection(result_words)
    return round(len(common_words) / len(product_words) * 100, 2)

# Identify shopping website
def retailer_type(link):
    domain = urlparse(str(link)).netloc.lower()

    if "amazon.in" in domain:
        return "Amazon India"
    elif "nykaa.com" in domain:
        return "Nykaa"
    elif "myntra.com" in domain:
        return "Myntra"
    elif "ubuy.co.in" in domain:
        return "Ubuy India"
    elif "desertcart.in" in domain:
        return "Desertcart India"
    elif "algenist.com" in domain:
        return "Official Brand Website"
    else:
        return "Other Retailer"

# Identify whether a URL looks like a shopping page
def link_type(title, link):
    title = str(title).lower()
    link = str(link).lower()
    domain = urlparse(link).netloc.lower()

    # Exclude videos and blogs
    if "youtube.com" in domain or "youtu.be" in domain:
        return "Non-Shopping Page"

    if "wordpress.com" in domain or "blogspot.com" in domain:
        return "Non-Shopping Page"

    # Official brand website
    if "algenist.com" in domain:
        if "/products/" in link:
            return "Official Brand Page"
        return "Non-Shopping Page"

    # Retail product pages
    shopping_domains = [
        "amazon.in",
        "nykaa.com",
        "ubuy.co.in",
        "desertcart.in",
        "kiwla.com",
        "crowcrowcrow.com",
        "esupli.com"
    ]

    if any(shop in domain for shop in shopping_domains):
        if any(word in title for word in [
            "review", "blog", "how to use", "youtube"
        ]):
            return "Non-Shopping Page"

        return "Product Page"

    return "Review Needed"

# Add matching information
df["Match Score"] = df.apply(
    lambda row: match_score(
        row["product_name"],
        row["result_title"]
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

# Final review status
def review_status(row):
    if row["Link Type"] == "Non-Shopping Page":
        return "Reject"

    if row["Match Score"] >= 70 and row["Link Type"] == "Product Page":
        return "Priority Review"

    if row["Match Score"] >= 70 and row["Link Type"] == "Official Brand Page":
        return "Official Page - Check India Availability"

    return "Manual Review"

df["Review Status"] = df.apply(review_status, axis=1)

# Sort best candidates first
df = df.sort_values(
    by=["Match Score"],
    ascending=False
)

# Save review file
df.to_csv("review_product_links.csv", index=False)

print("Improved product link matching completed!")
print("Review file saved: review_product_links.csv")
print()
print(df[[
    "product_name",
    "result_title",
    "Match Score",
    "Retailer",
    "Link Type",
    "Review Status"
]].to_string(index=False))
