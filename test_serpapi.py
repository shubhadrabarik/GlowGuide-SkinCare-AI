import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("SERPAPI_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
    exit()

params = {
    "engine": "google",
    "q": "Minimalist 2% Salicylic Acid Serum buy online India",
    "api_key": api_key
}

response = requests.get(
    "https://serpapi.com/search.json",
    params=params,
    timeout=30
)

print("Status code:", response.status_code)

if response.status_code == 200:
    data = response.json()

    print("\nSearch results:")

    for result in data.get("organic_results", [])[:5]:
        print("\nTitle:", result.get("title"))
        print("Link:", result.get("link"))

else:
    print(response.text)