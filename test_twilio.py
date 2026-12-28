
import os
import requests
import xml.etree.ElementTree as ET

from dotenv import load_dotenv
from twilio.request_validator import RequestValidator

load_dotenv()

base_url = os.getenv(
    "PUBLIC_BASE_URL", ""
).rstrip("/")

token = os.getenv("TWILIO_AUTH_TOKEN")

target_url = os.getenv(
    "TEST_WEBHOOK_URL",
    "http://127.0.0.1:8000/voice"
)

if not base_url.startswith("https://"):
    raise RuntimeError("PUBLIC_BASE_URL must use HTTPS")

if not token:
    raise RuntimeError("TWILIO_AUTH_TOKEN is missing")

params = {"CallSid": "CA_TEST"}

validator = RequestValidator(token)

signature = validator.compute_signature(
    base_url + "/voice",
    params
)

headers = {
    "X-Twilio-Signature": signature
}

print("Testing:", target_url)

unsigned = requests.post(
    target_url,
    data=params,
    timeout=90,
    allow_redirects=False
)

print("Unsigned request:", unsigned.status_code)

tampered = requests.post(
    target_url,
    data={"CallSid": "CA_TAMPERED"},
    headers=headers,
    timeout=90,
    allow_redirects=False
)

print("Tampered request:", tampered.status_code)

signed = requests.post(
    target_url,
    data=params,
    headers=headers,
    timeout=90,
    allow_redirects=False
)

print("Signed request:", signed.status_code)

assert unsigned.status_code == 403
assert tampered.status_code == 403
assert signed.status_code == 200

root = ET.fromstring(signed.text)

relay = root.find(".//ConversationRelay")

assert relay is not None

expected_url = (
    "wss://" + base_url[len("https://"):] + "/relay"
)

assert relay.get("url") == expected_url

print("ConversationRelay URL:", relay.get("url"))
print("All webhook security checks passed!")
