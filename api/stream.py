from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
import json
import base64

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/exotel/stream/{call_sid}")
async def stream_handler(websocket: WebSocket, call_sid: str):
    await websocket.accept()
    logger.info(f"🔌 WebSocket connected for call: {call_sid}")

    try:
        while True:
            message = await websocket.receive()

            if message["type"] == "websocket.disconnect":
                logger.info(f"📵 Call ended: {call_sid}")
                break

            if "text" in message:
                data = json.loads(message["text"])
                event = data.get("event", "unknown")

                if event == "connected":
                    logger.info("✅ Stream connected")

                elif event == "start":
                    logger.info(f"▶️  Stream started")

                elif event == "media":
                    payload = data.get("media", {}).get("payload", "")
                    audio_bytes = base64.b64decode(payload)
                    logger.info(f"🎵 Audio chunk: {len(audio_bytes)} bytes")

                elif event == "stop":
                    logger.info("⏹️  Stream stopped")
                    break

    except WebSocketDisconnect:
        logger.info(f"📵 Disconnected: {call_sid}")
    except Exception as e:
        logger.error(f"❌ Error: {e}")