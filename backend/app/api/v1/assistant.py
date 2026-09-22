from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

router = APIRouter()

class AssistantQuery(BaseModel):
    prompt: str
    current_route_id: Optional[str] = None
    vehicle_speed_mph: Optional[float] = 30.0

class AssistantResponse(BaseModel):
    query: str
    intent: str
    response_text: str
    suggested_action: Optional[str] = None
    metadata: Dict[str, Any] = {}

@router.post("/assistant/query", response_model=AssistantResponse)
def ask_route_assistant(body: AssistantQuery):
    q = body.prompt.lower().strip()

    if "why" in q and ("route" in q or "change" in q or "pick" in q):
        return AssistantResponse(
            query=body.prompt,
            intent="EXPLAIN_ROUTE",
            response_text="This route avoids heavy congestion on N Collins Street (22 mph) by routing through E Division St and Randol Mill Rd, saving 3 minutes with 2 fewer signal delays.",
            suggested_action="KEEP_CURRENT_ROUTE",
            metadata={"time_saved_min": 3, "signal_avoided_count": 2}
        )
    elif "easiest" in q:
        return AssistantResponse(
            query=body.prompt,
            intent="SWITCH_PROFILE",
            response_text="Switched to the 'Easiest' profile: routes via S Center St with wide multi-lane boulevards and only 4 simple turns.",
            suggested_action="SET_PROFILE_EASIEST",
            metadata={"turns_count": 4, "complexity_score": 0.16}
        )
    elif "light" in q or "signal" in q:
        return AssistantResponse(
            query=body.prompt,
            intent="SIGNAL_STATUS",
            response_text="Next signal at Randol Mill & Collins is currently GREEN (75% probability, ~15s remaining). You are on pace to make the phase.",
            suggested_action="MAINTAIN_SPEED",
            metadata={"next_signal": "SIG-ARL-006", "phase": "GREEN", "confidence": 0.82}
        )
    else:
        return AssistantResponse(
            query=body.prompt,
            intent="GENERAL_INFO",
            response_text="Arlington Live routing engine is active. Navigation is optimized for low cognitive load and current Arlington signal cycles.",
            suggested_action="NONE",
            metadata={}
        )
