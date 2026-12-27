import os
import asyncio
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from fastapi import WebSocket, WebSocketDisconnect
from voice_agent import VoiceSession
from twilio_helper import validate_twilio, create_twiml

load_dotenv()

app = FastAPI()

BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")


@app.get("/")
def home():
    return {
        "project": "ResolveAI",
        "status": "Running"
    }


@app.post("/voice")
async def voice(request: Request):

    if not BASE_URL.startswith("https://"):
        return Response("Public URL not configured", status_code=503)

    signature = request.headers.get("X-Twilio-Signature")
    params = await request.form()

    if not validate_twilio(
        BASE_URL + "/voice", params, signature
    ):
        return Response("Unauthorized", status_code=403)

    websocket_url = BASE_URL.replace("https://", "wss://", 1)

    return Response(
        create_twiml(websocket_url + "/relay"),
        media_type="application/xml"
    )


@app.websocket("/relay")
async def relay(websocket: WebSocket):

    websocket_url = BASE_URL.replace("https://", "wss://", 1) + "/relay"

    signature = websocket.headers.get("X-Twilio-Signature")

    if not BASE_URL.startswith("https://") or not validate_twilio(
        websocket_url, {}, signature
    ):
        await websocket.close(code=1008)
        return

    await websocket.accept()

    agent = VoiceSession()

    try:
        while True:
            data = await websocket.receive_json()

            if data.get("type") == "prompt" and data.get("last") is True:

                reply = await asyncio.to_thread(
                    agent.reply, data.get("voicePrompt", "")
                )

                await websocket.send_json({
                    "type": "text",
                    "token": reply,
                    "last": True,
                    "interruptible": True
                })

    except WebSocketDisconnect:
        print("Call disconnected")