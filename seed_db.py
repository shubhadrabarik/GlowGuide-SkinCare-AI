import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join('instance', 'skincare.db')
os.makedirs('instance', exist_ok=True)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Drop tables if exist (safe for re-seed)
c.execute("DROP TABLE IF EXISTS users")
c.execute("DROP TABLE IF EXISTS products")
c.execute("DROP TABLE IF EXISTS dermatologists")

# Create tables
c.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);
""")

c.execute("""
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    brand TEXT,
    price INTEGER,
    concern TEXT,
    skin_type TEXT,
    description TEXT,
    image_url TEXT,
    buy_link TEXT
);
""")

c.execute('''CREATE TABLE dermatologists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    qualification TEXT,
    location TEXT,
    contact TEXT,
    image_url TEXT
)''')


# Optionally insert a test user (password: test123)
test_pw = generate_password_hash("test123")
c.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)",
          ("Test User", "test@example.com", test_pw))

# Seed products (affordable Indian products with buy links)
products = [
    # Note: image_url points to static placeholder; replace with actual images if you download them.
    ("Plum 15% Niacinamide + Rice Water Serum", "Plum", 945, "acne,blemishes,texture", "Oily,Combination", 
     "Niacinamide serum to help control oil, blemishes and even skin tone.", "static/img/pluum.jpg",
     "https://www.nykaa.com/plum-niacinamide-serum-moisturizer-duo-with-rice-water/p/13416197"),
    ("The Derma Co 2% Salicylic Acid Gel Face Wash", "The Derma Co", 275, "acne,blackheads,oil-control", "Oily,Combination",
     "Salicylic acid gel face wash for oily and acne-prone skin.", "static/img/dermaco_salicylic_facewash.jpg",
     "https://www.nykaa.com/the-derma-co-2percent-salicylic-acid-gel-face-wash/p/17371002"),
    ("Mamaearth Tea Tree Foaming Face Wash", "Mamaearth", 359, "acne,oil-control", "Oily",
     "Tea tree + salicylic acid formula for acne and pimples.", "static/img/mamaearth_teatree_facewash.jpg",
     "https://www.nykaa.com/mamaearth-tea-tree-foaming-face-wash/p/1123476"),
    ("Dot & Key Vitamin C + Niacinamide Serum", "Dot & Key", 429, "dark-spots,hyperpigmentation,brightening", "All",
     "Vitamin C & Niacinamide serum for brightening and fading dark spots.", "static/img/dotkey_vitc_niacinamide_serum.jpg",
     "https://www.nykaa.com/dot-key-10percent-vitamin-c-e-5percent-niacinamide-face-serum/p/7329368"),
    ("Minimalist 2% Hyaluronic Acid + PGA Face Serum", "Minimalist", 569, "dryness,hydration", "Dry,Normal",
     "Lightweight hydrating serum with hyaluronic acid to boost moisture.", "static/img/minimalist_hyaluronic_serum.jpg",
     "https://www.nykaa.com/minimalist-hyaluronic-acid-2-face-serum/p/1067999"),
    ("Himalaya Purifying Neem Face Wash", "Himalaya", 189, "acne,pimples", "Oily,Combination",
     "Neem & turmeric based gentle cleanse that helps prevent pimples.", "static/img/himalaya_neem_facewash.jpg",
     "https://himalayawellness.in/products/himalaya-purifying-neem-face-wash"),
    ("Simple Refreshing Facial Wash", "Simple", 499, "sensitivity,cleanse", "Sensitive,Normal",
     "Gentle, soap-free face wash that cleanses without stripping skin.", "static/img/simple_refreshing_facewash.jpg",
     "https://www.simpleskincare.in/products/simple-kind-to-skin-refreshing-facial-wash-150ml"),
    ("Mamaearth Vitamin C Serum", "Mamaearth", 399, "brightening,dullness", "All",
     "Vitamin C serum to reduce dullness and pigmentation.", "static/img/mamaearth_vitc_serum.jpg",
     "https://www.nykaa.com/mamaearth-vitamin-c-daily-glow-face-serum/p/12002669?productId=12002669&pps=1&skuId=9239194"),
    ("Minimalist 5% Niacinamide Serum", "Minimalist", 399, "texture,pores,blemishes", "Oily,Combination",
     "Low strength niacinamide to improve texture & reduce pores.", "static/img/minimalist_5pct_niacinamide_serum.jpg",
     "https://www.nykaa.com/minimalist-niacinamide-05percent-face-serum/p/22050679"),
    ("Plum Hydrate Moisturizer", "Plum", 349, "dryness,hydration", "Dry,Normal",
     "Lightweight moisturizer for daily hydration.", "static/img/plum_o2_moisturizer.jpg",
     "https://www.nykaa.com/plum-thinkderma-2percent-niacinamide-rice-water-clear-moisture-gel-cream/p/10489448?productId=10489448&pps=1")
]

c.executemany("""INSERT INTO products
(name,brand,price,concern,skin_type,description,image_url,buy_link)
VALUES (?,?,?,?,?,?,?,?)""", products)

# Seed dermatologists
derms = [
    ("Dr. Sweta Vijay Nakhawa", "MBBS, MD (Dermatology) & Aesthetic Physician",
            "Mezzanine floor, Gopal Bhavan, Tembhi Naka, Thane 400602", 
              "+91-7208739502", "static/img/dr_sweta_vijay_nakhawa.jpg"),

    ("Dr. Asha Mourya", "MBBS, Dermatology & Cosmetic Skin Specialist", 
      "1st Floor, A/110 Asavari Co-op HSG Society, Shastri Nagar Naka, Thane West", 
           "7021177202", "static/img/dr_asha_mourya.jpg"),

   ("Dr. Sanjivani Thombre", "MBBS, DVD – Dermatology & Cosmetology",
         "Shreesai Skin Clinic & Laser Center, Thane", 
               "9892247038", "static/img/dr_sanjivani_thombre.jpg")

]
c.executemany("INSERT INTO dermatologists (name,qualification,location,contact,image_url) VALUES (?,?,?,?,?)", derms)

conn.commit()
conn.close()
print("Database created at:", DB_PATH)
