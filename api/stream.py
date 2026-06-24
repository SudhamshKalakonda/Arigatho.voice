from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
import json
import base64
import asyncio
from core.sarvam_stt import SarvamSTTStream

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/exotel/stream/{call_sid}")
async def stream_handler(websocket: WebSocket, call_sid: str):
    await websocket.accept()
    logger.info(f"🔌 WebSocket connected for call: {call_sid}")

    # Open Sarvam STT connection
    stt = SarvamSTTStream()
    await stt.connect()

    try:
        while True:
            message = await websocket.receive()

            if message["type"] == "websocket.disconnect":
                logger.info(f"📵 Call ended: {call_sid}")
                break

            if "text" in message:
                data  = json.loads(message["text"])
                event = data.get("event", "unknown")

                if event == "connected":
                    logger.info("✅ Stream connected")

                elif event == "start":
                    logger.info("▶️  Stream started — listening...")

                elif event == "media":
                    # 1. Decode base64 audio from Exotel
                    payload    = data.get("media", {}).get("payload", "")
                    raw_audio  = base64.b64decode(payload)

                    # 2. Send raw bytes to Sarvam STT
                    await stt.send_audio(raw_audio)

                    # 3. Check if Sarvam has a transcript ready
                    transcript = await stt.receive_transcript()
                    if transcript:
                        logger.info(f"🎤 Client said: {transcript}")

                elif event == "stop":
                    logger.info("⏹️  Stream stopped")
                    break

    except WebSocketDisconnect:
        logger.info(f"📵 Disconnected: {call_sid}")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
    finally:
        await stt.close()