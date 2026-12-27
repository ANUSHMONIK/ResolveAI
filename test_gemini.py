import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found!")
    exit()

print("API key loaded successfully.")
print("Connecting to Gemini...")

url = (
    "https://generativelanguage.googleapis.com"
    "/v1beta/models/gemini-3.5-flash-lite:generateContent")

try:
    response = requests.post(
        url,
        headers={"x-goog-api-key": api_key},
        json={
            "contents": [
                {"parts": [{"text": "Say hello"}]}
            ]
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if response.ok:
        print(response.json()["candidates"][0]["content"]["parts"][0]["text"])
    else:
        print("Gemini returned an API error.")

except requests.exceptions.Timeout:
    print("Connection timed out.")

except requests.exceptions.RequestException:
    print("Network connection failed.")