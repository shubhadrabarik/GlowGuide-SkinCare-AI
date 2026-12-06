# Skincare Recommendation System (Flask)

## Overview
Personalized product recommendations + dermatologist contacts. Built with Flask + SQLite. Auth via sessions.

## Setup
1. Python 3.13 and pip.
2. `pip install -r requirements.txt`
3. `python seed_db.py`
4. `python app.py`
5. Open http://127.0.0.1:5000/

## Notes
- Product buy links reference Nykaa / brand pages. See seed_db.py.
- Replace `static/img/placeholder.png` with real product images you download and update `products.image_url` (or re-run seeding).
- Change `app.secret_key` before deploying.
