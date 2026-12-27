import os
import requests
from dotenv import load_dotenv
from twilio.request_validator import RequestValidator

load_dotenv()

base_url = os.getenv("PUBLIC_BASE_URL").rstrip("/")
token = os.getenv("TWILIO_AUTH_TOKEN")

params = {"CallSid": "CA_TEST"}

validator = RequestValidator(token)

signature = validator.compute_signature(
    base_url + "/voice",
    params
)

local_url = "http://127.0.0.1:8000/voice"

unsigned = requests.post(local_url, data=params)
print("Unsigned request:", unsigned.status_code)

signed = requests.post(
    local_url,
    data=params,
    headers={"X-Twilio-Signature": signature}
)

print("Signed request:", signed.status_code)
print(signed.text)