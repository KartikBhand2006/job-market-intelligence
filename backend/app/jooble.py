
import os
import requests
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
JOOBLE_API_KEY = os.getenv("JOOBLE_API_KEY")

def search_jooble_jobs(keyword, location):
    if not JOOBLE_API_KEY:
        raise ValueError("Jooble API key not found in .env")

    url = f"https://in.jooble.org/api/{JOOBLE_API_KEY}"

    payload = {
        "keywords": keyword,
        "location": location
    }

    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()

    return response.json()
