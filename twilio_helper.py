import os
from dotenv import load_dotenv
from twilio.request_validator import RequestValidator
from xml.etree.ElementTree import Element, SubElement, tostring

load_dotenv()


def validate_twilio(url, params, signature):
    token = os.getenv("TWILIO_AUTH_TOKEN")

    if not token or not signature:
        return False

    validator = RequestValidator(token)

    return validator.validate(url, params, signature)


def create_twiml(websocket_url):
    response = Element("Response")
    connect = SubElement(response, "Connect")

    SubElement(
        connect,
        "ConversationRelay",
        url=websocket_url,
        welcomeGreeting="Welcome to ResolveAI. How can I help you today?",
        language="en-US",
        interruptible="any"
    )

    return tostring(response, encoding="unicode")


if __name__ == "__main__":
    print(create_twiml("wss://example.com/relay"))