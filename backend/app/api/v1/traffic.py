from fastapi import APIRouter
from typing import List, Dict, Any
from datetime import datetime, timezone
from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.traffic.traffic_feed import traffic_service

router = APIRouter()

@router.get("/traffic", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
def get_traffic_corridors():
    """
    Returns live corridor traffic speeds wrapped in LiveDataEnvelopes.
    Explicitly labeled as ESTIMATED with fresh_until expiration.
    """
    corridors = traffic_service.get_corridors()
    now = datetime.now(timezone.utc)
    envelopes = []

    for c in corridors:
        cid = c["corridor_id"]
        envelopes.append(
            freshness_engine.wrap(
                entity_id=cid,
                entity_type="traffic_speed",
                value={
                    "name": c["name"],
                    "speed_mph": c["speed_mph"],
                    "speed_limit_mph": c["speed_limit_mph"],
                    "status": c["status"]
                },
                source_provider="arlington_traffic_mesh",
                source_id=cid,
                observed_at=now,
                confidence=c["confidence"],
                target_state=DataState.OBSERVED,
                custom_ttl_sec=45 # Traffic speeds expire after 45s
            )
        )
    return envelopes
