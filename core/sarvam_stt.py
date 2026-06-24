import base64
import logging
import asyncio
from sarvamai import AsyncSarvamAI
from core.config import SARVAM_API_KEY

logger = logging.getLogger(__name__)

class SarvamSTTStream:
    """
    Streams audio to Sarvam STT using official SDK.
    Sends audio chunks → receives transcripts.
    """

    def __init__(self):
        self.client    = AsyncSarvamAI(api_subscription_key=SARVAM_API_KEY)
        self.ws        = None
        self.connected = False
        self._ctx      = None

    async def connect(self):
        """Open Sarvam STT WebSocket connection."""
        try:
            self._ctx = self.client.speech_to_text_streaming.connect(
                model="saaras:v3",
                mode="transcribe",
                language_code="unknown",
                sample_rate=8000,
                input_audio_codec="pcm_s16le",
                high_vad_sensitivity=True,
                vad_signals=True,
            )
            self.ws        = await self._ctx.__aenter__()
            self.connected = True
            logger.info("🔗 Sarvam STT connected")
        except Exception as e:
            logger.error(f"❌ Sarvam STT connect failed: {e}")
            self.connected = False

    async def send_audio(self, raw_audio: bytes):
        """Send raw PCM audio bytes to Sarvam."""
        if not self.connected or not self.ws:
            return
        try:
            audio_b64 = base64.b64encode(raw_audio).decode("utf-8")
            await self.ws.transcribe(
                audio=audio_b64,
                encoding="audio/wav",
                sample_rate=8000,
            )
        except Exception as e:
            logger.error(f"❌ Sarvam send failed: {e}")
            self.connected = False

    async def receive_transcript(self) -> str | None:
        """
        Try to receive a message from Sarvam.
        Returns transcript string or None.
        """
        if not self.connected or not self.ws:
            return None
        try:
            message = await asyncio.wait_for(
                self.ws.recv(),
                timeout=0.05  # 50ms — non-blocking
            )
            if message is None:
                return None

            # Log raw message so we understand the structure
            logger.info(f"📨 Sarvam message: {message}")

            if hasattr(message, "type"):
                if message.type == "events":
                    signal = getattr(message.data, "signal_type", "")
                    if signal == "START_SPEECH":
                        logger.info("🗣️  Speech started")
                    elif signal == "END_SPEECH":
                        logger.info("🔇 Speech ended")
                    return None

                elif message.type == "data":
                    transcript = getattr(message.data, "transcript", "")
                    if transcript:
                        return transcript

        except asyncio.TimeoutError:
            pass  # no message yet — normal
        except Exception as e:
            logger.error(f"❌ Sarvam receive failed: {e}")
            self.connected = False
        return None

    async def close(self):
        """Close Sarvam WebSocket."""
        if self._ctx and self.ws:
            try:
                await self._ctx.__aexit__(None, None, None)
            except Exception:
                pass
        self.connected = False
        logger.info("🔌 Sarvam STT closed")