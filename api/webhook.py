from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.api_route("/exotel/incoming-call", methods=["GET", "POST"])
async def incoming_call(request: Request):
    if request.method == "POST":
        form = await request.form()
        params = dict(form)
    else:
        params = dict(request.query_params)

    call_sid  = params.get("CallSid", "unknown")
    call_from = params.get("CallFrom") or params.get("From", "unknown")
    call_to   = params.get("CallTo") or params.get("To", "unknown")

    logger.info(f"📞 New call received!")
    logger.info(f"   Call ID : {call_sid}")
    logger.info(f"   From    : {call_from}")
    logger.info(f"   To      : {call_to}")

    # Simple OK response — Stream applet handles the WebSocket
    return PlainTextResponse(content="OK")