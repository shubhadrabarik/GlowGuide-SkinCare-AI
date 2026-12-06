import pandas as pd

df = pd.read_csv("review_50_product_links.csv")

best = df[
    (df["Review Status"] == "Priority Review") &
    (df["Link Type"] == "Product Page") &
    (df["Match Score"] >= 70)
].copy()

best = best.sort_values("Match Score", ascending=False)

best = best.drop_duplicates(subset=["id"], keep="first")

best.to_csv("best_50_product_links_review.csv", index=False)

print("Shortlist created!")
print("Unique products selected:", len(best))
print("Saved to: best_50_product_links_review.csv")

print(
    best[
        ["id", "product_name", "result_title",
         "Match Score", "Retailer", "candidate_link"]
    ].to_string(index=False)
)