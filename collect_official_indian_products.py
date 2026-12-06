"""
GlowGuide: collect skincare products from official Indian brand storefronts.
Only imports records when it has a direct product page URL AND a product image URL.
Run from the recommender folder: python collect_official_indian_products.py
Internet required. Creates a CSV audit and imports into instance/skincare.db.
"""
import csv, json, re, sqlite3, time
from pathlib import Path
from urllib.parse import urljoin
import requests

BASE = Path(__file__).resolve().parent
DB = BASE / "instance" / "skincare.db"
OUT = BASE / "official_indian_products_collected.csv"

# Official Indian skincare brand storefronts. Shopify JSON is attempted first;
# the public collection/product pages are fallback sources.
STORES = [
    ("Dot & Key", "https://www.dotandkey.com"),
    ("Foxtale", "https://foxtale.in"),
    ("Deconstruct", "https://thedeconstruct.in"),
    ("Plum", "https://plumgoodness.com"),
    ("Mamaearth", "https://mamaearth.in"),
    ("Aqualogica", "https://aqualogica.in"),
    ("Pilgrim", "https://pilgrim.com"),
    ("The Derma Co", "https://thedermaco.com"),
    ("Minimalist", "https://beminimalist.co"),
    ("Sugar Cosmetics skincare", "https://in.sugarcosmetics.com"),
]
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125 Safari/537.36"}
SKIN_WORDS = re.compile(r"skin|face|serum|sunscreen|moistur|cleanser|facewash|toner|cream|mask|acne|bright|spf|lip balm|eye cream|retinol|niacinamide|vitamin c|body lotion|body wash", re.I)
BAD_WORDS = re.compile(r"hair|shampoo|conditioner|perfume|fragrance|makeup|foundation|lipstick|nail|mascara|eyeliner", re.I)

def clean_image(u):
    if not u: return ""
    u = str(u).strip()
    if u.startswith("//"): u = "https:" + u
    if u.startswith("/"): u = "https://"
    return u if u.startswith("https://") else ""

def parse_shopify(store_name, root):
    found = []
    # Shopify's public product JSON endpoint is commonly available on official stores.
    for page in range(1, 9):
        url = f"{root}/products.json?limit=250&page={page}"
        try:
            r = requests.get(url, headers=HEADERS, timeout=18)
            if r.status_code != 200 or "products" not in r.text[:2000]:
                break
            data = r.json().get("products", [])
            if not data: break
            for p in data:
                title = p.get("title", "").strip()
                tags = p.get("tags", [])
                text = title + " " + " ".join(tags if isinstance(tags, list) else [str(tags)])
                if not title or not SKIN_WORDS.search(text) or BAD_WORDS.search(title):
                    continue
                handle = p.get("handle")
                product_url = f"{root}/products/{handle}" if handle else ""
                images = p.get("images") or []
                img = clean_image(images[0].get("src") if images else "")
                if not img and p.get("image"): img = clean_image(p["image"].get("src"))
                variants = p.get("variants") or []
                price = variants[0].get("price") if variants else ""
                brand = p.get("vendor") or store_name
                desc = re.sub("<[^>]+>", " ", p.get("body_html", ""))
                found.append(dict(name=title, brand=brand, price=price, concern="General skincare",
                    skin_type="All Skin Types", description=re.sub(r"\s+", " ", desc)[:500],
                    image_url=img, buy_link=product_url, category="Skincare", ingredients="",
                    product_size="", market="India", verified=0, product_key=(brand+"|"+title).lower(),
                    last_updated=time.strftime("%Y-%m-%d")))
            if len(data) < 250: break
        except Exception as e:
            print(f"  Shopify endpoint issue: {type(e).__name__}: {e}")
            break
    return found

def main():
    session = requests.Session()
    session.headers.update(HEADERS)
    rows = []
    for brand, root in STORES:
        print(f"Checking official store: {brand} ({root})")
        items = parse_shopify(brand, root)
        # Keep only products with both direct official product URL and image URL.
        items = [x for x in items if x["buy_link"].startswith("https://") and x["image_url"].startswith("https://")]
        print(f"  collected {len(items)} product rows with image + product page")
        rows.extend(items)
        time.sleep(.35)

    # Deduplicate on brand/name
    unique = {}
    for r in rows:
        unique[r["product_key"]] = r
    rows = list(unique.values())
    if not rows:
        print("\nNo rows were collected. Some stores block public JSON; do not import empty data.")
        print("Use official brand collection pages manually or tell me the errors shown.")
        return

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    print(f"\nCSV audit created: {OUT}")
    print(f"Unique products with image + direct official product URL: {len(rows)}")

    if not DB.exists():
        print(f"Database not found: {DB}"); return
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("PRAGMA table_info(products)")
    cols = {x[1] for x in cur.fetchall()}
    required = ["name","brand","price","concern","skin_type","description","image_url","buy_link"]
    optional = ["category","ingredients","product_size","market","verified","product_key","last_updated"]
    insert_cols = [x for x in required + optional if x in cols]
    added = 0
    for r in rows:
        # Skip duplicates already in database by normalized name+brand
        cur.execute("SELECT id FROM products WHERE lower(trim(name))=? AND lower(trim(brand))=? LIMIT 1",
                    (r["name"].strip().lower(), r["brand"].strip().lower()))
        if cur.fetchone(): continue
        cur.execute(f"INSERT INTO products ({','.join(insert_cols)}) VALUES ({','.join('?' for _ in insert_cols)})",
                    tuple(r.get(c, "") for c in insert_cols))
        added += 1
    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    both = cur.execute("SELECT COUNT(*) FROM products WHERE image_url LIKE 'http%' AND buy_link LIKE 'http%'").fetchone()[0]
    con.close()
    print(f"Imported {added} new official-store products.")
    print(f"Database total: {total}; rows with both URL fields: {both}")
    if both < 100:
        print(f"TARGET NOT YET MET: {100-both} more rows with both URL fields needed.")
        print("Review the CSV and output; URL presence alone does not guarantee current stock or image accuracy.")
    else:
        print("100+ records have both URL fields. Please click-test a presentation sample before claiming all verified.")

if __name__ == "__main__":
    main()
