
import webbrowser
from threading import Timer
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
import sqlite3
import os
from werkzeug.security import check_password_hash, generate_password_hash

APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Render database location
DB_PATH = os.path.join(APP_DIR, 'instance', 'skincare.db')

# Database bundled with the project for first deployment
SOURCE_DB_PATH = os.path.join(
    APP_DIR, 'database', 'render_skincare.db'
)

# Create instance folder if it doesn't exist
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Copy the bundled database only if the working database is missing
if not os.path.exists(DB_PATH) and os.path.exists(SOURCE_DB_PATH):
    import shutil
    shutil.copy2(SOURCE_DB_PATH, DB_PATH)
    print("Database initialized from bundled skincare database.")

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'glowguide_development_secret_change_later'


# ---------- Database ----------

def get_db():
    db = getattr(g, '_database', None)

    if db is None:
        if not os.path.exists(DB_PATH):
            raise RuntimeError(f"Database not found: {DB_PATH}")

        db = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
        g._database = db

    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)

    if db is not None:
        db.close()


# ---------- Home ----------

@app.route('/')
def home():
    return render_template('home.html')


# ---------- Registration ----------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        pwd = request.form.get('password', '')
        cpwd = request.form.get('confirm_password', '')

        if not name or not email or not pwd:
            flash("All fields are required.", "danger")
            return render_template('register.html')

        if pwd != cpwd:
            flash("Passwords do not match.", "danger")
            return render_template('register.html')

        db = get_db()

        try:
            db.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(pwd))
            )
            db.commit()

            flash("Registration successful. Please login.", "success")
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            flash("Email already registered. Try logging in.", "warning")
            return render_template('register.html')

    return render_template('register.html')


# ---------- Login ----------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        pwd = request.form.get('password', '')

        db = get_db()

        user = db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and check_password_hash(user['password'], pwd):
            session['user_id'] = user['id']
            session['user_name'] = user['name']

            flash("Login successful", "success")
            return redirect(url_for('questionnaire'))

        flash("Invalid credentials.", "danger")
        return render_template('login.html')

    return render_template('login.html')


# ---------- Logout ----------

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for('home'))


# ---------- Login Required ----------

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for('login'))

        return f(*args, **kwargs)

    return decorated


# ---------- Questionnaire ----------

@app.route('/questionnaire', methods=['GET', 'POST'])
@login_required
def questionnaire():
    if request.method == 'POST':
        age = request.form.get('age', '18')
        gender = request.form.get('gender', '')
        skin_color = request.form.get('skin_color', '')
        skin_type = request.form.get('skin_type', '')
        skin_issues = request.form.get('skin_issues', '').strip()

        try:
            budget = float(request.form.get('budget', 999999))
        except (ValueError, TypeError):
            budget = 999999

        session['questionnaire'] = {
            'age': age,
            'gender': gender,
            'skin_color': skin_color,
            'skin_type': skin_type,
            'skin_issues': skin_issues,
            'budget': budget
        }

        return redirect(url_for('recommend'))

    return render_template('questionnaire.html')


# ---------- Product Recommendations ----------

@app.route('/recommend')
@login_required
def recommend():
    q = session.get('questionnaire')

    if not q:
        flash("Please fill questionnaire first.", "warning")
        return redirect(url_for('questionnaire'))

    db = get_db()

    try:
        age = int(q.get('age', 18))
    except (ValueError, TypeError):
        age = 18

    skin_type = str(q.get('skin_type', '')).strip().lower()
    skin_tone = str(q.get('skin_color', '')).strip().lower()
    issues = str(q.get('skin_issues', '')).strip().lower()

    try:
        budget = float(q.get('budget', 999999))
    except (ValueError, TypeError):
        budget = 999999

    rows = db.execute("SELECT * FROM products").fetchall()

    eligible_products = []

    # Keep affordable products with valid image and purchase links
    for row in rows:
        product = dict(row)

        image_url = str(product.get('image_url') or '').strip()
        buy_link = str(product.get('buy_link') or '').strip()

        if not image_url.startswith(('http://', 'https://')):
            continue

        if not buy_link.startswith(('http://', 'https://')):
            continue

        try:
            price = float(
                str(product.get('price', ''))
                .replace('₹', '')
                .replace(',', '')
                .strip()
            )
        except (ValueError, TypeError):
            continue

        if price > budget:
            continue

        product['price'] = price
        product['display_link'] = buy_link
        product['link_label'] = 'Buy Now'

        eligible_products.append(product)

    # Skin-type matching keywords
    skin_keywords = {
        'oily': [
            'oil control', 'oil-free', 'oil free', 'mattifying',
            'sebum', 'salicylic acid', 'niacinamide', 'gel',
            'lightweight', 'non-comedogenic'
        ],
        'dry': [
            'hydrating', 'hydration', 'moisturizer', 'moisturiser',
            'ceramide', 'glycerin', 'hyaluronic acid', 'shea butter'
        ],
        'combination': [
            'balancing', 'hydrating', 'lightweight',
            'niacinamide', 'gel'
        ],
        'sensitive': [
            'soothing', 'calming', 'gentle', 'fragrance-free',
            'fragrance free', 'barrier repair', 'centella',
            'cica', 'aloe vera'
        ],
        'normal': [
            'daily care', 'hydrating', 'moisturizing',
            'moisturising', 'gentle'
        ]
    }

    concern_keywords = {
        'acne': ['acne', 'blemish', 'salicylic acid', 'non-comedogenic'],
        'pimple': ['acne', 'blemish', 'salicylic acid'],
        'dark spot': ['dark spot', 'pigmentation', 'brightening', 'vitamin c', 'niacinamide'],
        'pigmentation': ['pigmentation', 'dark spot', 'brightening', 'vitamin c', 'niacinamide'],
        'blackhead': ['blackhead', 'salicylic acid', 'exfoliating'],
        'dryness': ['hydrating', 'hydration', 'ceramide', 'glycerin', 'hyaluronic acid'],
        'wrinkle': ['anti-aging', 'anti ageing', 'retinol', 'peptide'],
        'dull': ['brightening', 'vitamin c', 'glow', 'exfoliating'],
        'redness': ['soothing', 'calming', 'centella', 'cica', 'aloe vera']
    }

    teen_avoid_terms = [
        'retinol', 'retinal', 'anti-aging',
        'anti ageing', 'anti-ageing', 'wrinkle treatment'
    ]

    teen_gentle_terms = [
        'gentle', 'hydrating', 'fragrance-free',
        'fragrance free', 'soothing', 'aloe vera'
    ]

    issue_terms = [
        term for term in concern_keywords if term in issues
    ]

    plain_issue_words = [
        word for word in issues.replace(',', ' ').split()
        if len(word) > 2
    ]

    scored_products = []

    # Score eligible products
    for product in eligible_products:
        name = str(product.get('name', '')).lower()
        brand = str(product.get('brand', '')).lower()
        concern = str(product.get('concern', '')).lower()
        description = str(product.get('description', '')).lower()
        product_skin = str(product.get('skin_type', '')).lower()

        searchable = ' '.join([
            name, brand, concern, description, product_skin
        ])

        score = 0
        concern_match = False

        if skin_type and skin_type in product_skin:
            score += 5

        elif 'all' in product_skin or 'any' in product_skin:
            score += 2

        for term in skin_keywords.get(skin_type, []):
            if term in searchable:
                score += 2

        for issue in issue_terms:
            for term in concern_keywords[issue]:
                if term in searchable:
                    score += 3
                    concern_match = True
                    break

        for word in plain_issue_words:
            if word in concern:
                score += 3
                concern_match = True
            elif word in description or word in name:
                score += 1
                concern_match = True

        if age < 18:
            if any(term in searchable for term in teen_avoid_terms):
                score -= 8

            if any(term in searchable for term in teen_gentle_terms):
                score += 2

        product['match_score'] = score
        product['concern_match'] = concern_match

        scored_products.append((score, product))

    scored_products.sort(key=lambda item: item[0], reverse=True)

    # Products that match the entered concerns
    if issues:
        relevant_products = [
            item for item in scored_products
            if item[0] > 0 and item[1].get('concern_match')
        ]
    else:
        relevant_products = [
            item for item in scored_products if item[0] > 0
        ]

    # Brand-diverse recommendation selection
    # First collect the best product from each brand
    brand_groups = {}

    for score, product in scored_products:
        brand = str(product.get('brand') or '').strip()

        if not brand:
            brand = 'Unknown Brand'

        brand_key = brand.lower()

        if brand_key not in brand_groups:
            brand_groups[brand_key] = {
                'display_name': brand,
                'products': []
            }

        brand_groups[brand_key]['products'].append((score, product))

    # Sort every brand's products by their score
    for group in brand_groups.values():
        group['products'].sort(key=lambda item: item[0], reverse=True)

    selected = []
    selected_ids = set()

    # Choose one top product per brand first
    for brand_key, group in brand_groups.items():
        if group['products']:
            score, product = group['products'].pop(0)

            product_id = str(
                product.get('id') or product.get('name')
            ).strip().lower()

            if product_id not in selected_ids:
                selected.append((score, product))
                selected_ids.add(product_id)

        if len(selected) >= 8:
            break

    # Fill remaining slots using the next best products from brands
    while len(selected) < 8:
        added = False

        for group in brand_groups.values():
            if group['products']:
                score, product = group['products'].pop(0)

                product_id = str(
                    product.get('id') or product.get('name')
                ).strip().lower()

                if product_id not in selected_ids:
                    selected.append((score, product))
                    selected_ids.add(product_id)
                    added = True

            if len(selected) >= 8:
                break

        if not added:
            break

    products = [product for score, product in selected[:8]]

    no_match = len(relevant_products) == 0

    # Dermatologists
    derms = db.execute(
        "SELECT * FROM dermatologists"
    ).fetchall()

    summary = (
        f"Personalized shortlist for age {age}, "
        f"{skin_type or 'unspecified'} skin, "
        f"concerns: {issues or 'general skincare'}, "
        f"budget ₹{budget}. Showing up to 8 products "
        f"from different brands when available."
    )

    pigmentation_terms = [
        'dark spot', 'pigmentation', 'hyperpigmentation',
        'acne marks', 'post acne marks', 'uneven skin tone'
    ]

    has_pigmentation_concern = any(
        term in issues for term in pigmentation_terms
    )

    if has_pigmentation_concern:
        skin_tone_note = (
            "Your selected skin tone is included as extra context only. "
            "For dark marks or uneven tone, prioritize gentle products "
            "and daily broad-spectrum sunscreen."
        )
    else:
        skin_tone_note = (
            "Skin tone is optional context. Recommendations are mainly "
            "based on skin type, stated concerns, age-aware rules, "
            "and budget."
        )

    # Terminal debugging information
    print("\n------ GLOWGUIDE RECOMMENDATION DEBUG ------")
    print("Eligible products:", len(eligible_products))
    print("Brands available:", len(brand_groups))
    print("Products selected:", len(products))
    print("Brands selected:", [p.get('brand') for p in products])
    print("-------------------------------------------\n")

    return render_template(
        'recommend.html',
        summary=summary,
        products=products,
        dermatologists=derms,
        no_match=no_match,
        skin_tone_note=skin_tone_note,
        age=age
    )


# ---------- Test Route ----------

@app.route('/test')
def test():
    return "Flask is running the correct app.py file!"


# ---------- Run Application ----------

if __name__ == '__main__':
    if not os.path.exists(DB_PATH):
        print("Database not found:", DB_PATH)

    Timer(
        1,
        lambda: webbrowser.open("http://127.0.0.1:5000")
    ).start()

    app.run(debug=True, use_reloader=False)
