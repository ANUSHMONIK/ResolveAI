import ssl
import certifi
import os
import asyncio
import json
import websockets
from dotenv import load_dotenv
from twilio.request_validator import RequestValidator

load_dotenv()

base_url = os.getenv("PUBLIC_BASE_URL").rstrip("/")
token = os.getenv("TWILIO_AUTH_TOKEN")

ws_url = base_url.replace("https://", "wss://", 1) + "/relay"

validator = RequestValidator(token)
signature = validator.compute_signature(ws_url, {})
ssl_context = ssl.create_default_context(
    cafile=certifi.where()
)


async def test():
   async with websockets.connect(
    ws_url,
    ssl=ssl_context,
    additional_headers={
        "X-Twilio-Signature": signature
    }
) as ws:

        print("Connected to ResolveAI!")

        while True:
            message = await asyncio.to_thread(input, "You: ")

            if message.lower() == "exit":
                break

            await ws.send(json.dumps({
                "type": "prompt",
                "voicePrompt": message,
                "last": True
            }))

            response = json.loads(await ws.recv())
            print("ResolveAI:", response["token"])


asyncio.run(test())