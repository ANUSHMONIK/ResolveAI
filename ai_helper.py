import os
import requests
from dotenv import load_dotenv

load_dotenv()

def classify_problem(problem):
    api_key = os.getenv("GEMINI_API_KEY")

    url = (
        "https://generativelanguage.googleapis.com"
        "/v1beta/models/gemini-3.5-flash-lite:generateContent"
    )

    prompt = f"""
    Classify this IT support issue: {problem}

    Choose exactly one category:
    vpn, password, wifi, email, other.

    Return only the category name.
    """

    try:
        response = requests.post(
            url,
            headers={"x-goog-api-key": api_key},
            json={
                "contents": [
                    {"parts": [{"text": prompt}]}
                ]
            },
            timeout=15
        )

        response.raise_for_status()

        category = response.json()["candidates"][0]["content"]["parts"][0]["text"]

        category = category.lower().strip()

        if category in ["vpn", "password", "wifi", "email", "other"]:
            return category

        return "other"

    except (requests.exceptions.RequestException, KeyError, IndexError):
        return "other"


if __name__ == "__main__":
    problem = input("Describe your IT problem: ")
    print("AI identified category:", classify_problem(problem))