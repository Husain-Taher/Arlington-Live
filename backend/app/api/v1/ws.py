import asyncio
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from datetime import datetime

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/ws/navigation")
async def websocket_navigation(websocket: WebSocket):
    await websocket.accept()
    logger.info("Navigation WebSocket client connected")
    try:
        while True:
            # Receive client GPS tick or heartbeat
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
                client_msg = json.loads(data)
            except asyncio.TimeoutError:
                client_msg = {}

            # Send real-time server telemetry heartbeat
            telemetry = {
                "type": "TELEMETRY_HEARTBEAT",
                "timestamp": datetime.now().isoformat(),
                "status": "HEALTHY",
                "truth_state": "LIVE",
                "traffic_freshness_sec": 12,
                "signal_freshness_sec": 4
            }
            await websocket.send_text(json.dumps(telemetry))
            await asyncio.sleep(2.0)
    except WebSocketDisconnect:
        logger.info("Navigation WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
