import logging
from fastapi import FastAPI
from api.webhook import router as webhook_router
from api.health import router as health_router
from api.stream import router as stream_router  # ← add this

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

app = FastAPI(title="Voice Agent")

app.include_router(health_router)
app.include_router(webhook_router)
app.include_router(stream_router)  # ← add this

@app.on_event("startup")
async def startup():
    logging.info("🚀 Voice Agent starting up...")