import webbrowser
from threading import Timer
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
import sqlite3
import os
from werkzeug.security import check_password_hash, generate_password_hash

APP_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(APP_DIR, 'instance', 'skincare.db')

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'replace_this_with_a_random_secret_in_production'


# ---------- Database ----------
def get_db():
    db = getattr(g, '_database', None)

    if db is None:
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

        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        pwd = request.form['password']
        cpwd = request.form['confirm_password']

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

        email = request.form['email'].strip().lower()
        pwd = request.form['password']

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

        else:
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

    from functools import wraps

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

        print("QUESTIONNAIRE FORM SUBMITTED!")

        age = request.form.get('age', '')
        gender = request.form.get('gender', '')
        skin_color = request.form.get('skin_color', '')
        skin_type = request.form.get('skin_type', '')
        skin_issues = request.form.get('skin_issues', '').strip()

        # NEW: Save user's budget
        budget = int(request.form.get('budget', 999999))

        session['questionnaire'] = {
            'age': age,
            'gender': gender,
            'skin_color': skin_color,
            'skin_type': skin_type,
            'skin_issues': skin_issues,
            'budget': budget
        }

        print("QUESTIONNAIRE SAVED IN SESSION!")
        print("USER BUDGET:", budget)
        print("REDIRECTING TO RECOMMENDATIONS!")

        return redirect('/recommend')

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

    skin_type = q.get('skin_type', '').strip().lower()
    issues = q.get('skin_issues', '').strip().lower()
    budget = int(q.get('budget', 999999))

    # Fetch all products
    all_products = db.execute(
        "SELECT * FROM products"
    ).fetchall()

    print("DATABASE PRODUCTS:", len(all_products))
    print("USER BUDGET:", budget)

    # Filter products by budget
    affordable_products = []

    for product in all_products:

        try:
            price = float(
                str(product['price']).replace('₹', '').replace(',', '').strip()
            )
        except (ValueError, TypeError):
            continue

        if price <= budget:
            affordable_products.append(product)

    print("PRODUCTS WITHIN BUDGET:", len(affordable_products))

    # Prepare concern keywords
    keywords = [
        word for word in issues.replace(",", " ").split()
        if len(word) > 2
    ]

    scored_products = []

    # Score affordable products
    for product in affordable_products:

        product_skin = (product['skin_type'] or '').lower()
        concern = (product['concern'] or '').lower()
        description = (product['description'] or '').lower()
        name = (product['name'] or '').lower()

        score = 0

        # Skin type matching
        if skin_type and skin_type in product_skin:
            score += 5
        elif 'all' in product_skin:
            score += 2

        # Concern matching
        for keyword in keywords:

            if keyword in concern:
                score += 4

            if keyword in description:
                score += 2

            if keyword in name:
                score += 1

        scored_products.append((score, product))

    # Sort by relevance
    scored_products.sort(
        key=lambda item: item[0],
        reverse=True
    )

    products = [
        product for score, product in scored_products
    ]

    no_match = not any(
        score > 0 for score, product in scored_products
    )

    derms = db.execute(
        "SELECT * FROM dermatologists"
    ).fetchall()

    summary = (
        f"Based on your {skin_type} skin and concerns: {issues}, budget ₹{budget}"
        if issues
        else f"Based on your {skin_type} skin, budget ₹{budget}"
    )

    print("PRODUCTS SENT TO PAGE:", len(products))

    return render_template(
        'recommend.html',
        summary=summary,
        products=products,
        dermatologists=derms,
        no_match=no_match
    )


@app.route('/test')
def test():
    print("TEST ROUTE WORKING!")
    return "Flask is running the correct app.py file!"
# ---------- Run Application ----------
if __name__ == '__main__':

    if not os.path.exists(DB_PATH):
        print("Database not found. Run seed_db.py first to create DB at", DB_PATH)

    Timer(1, lambda: webbrowser.open("http://127.0.0.1:5000")).start()

app.run(debug=True, use_reloader=False)