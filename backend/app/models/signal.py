from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.common import TruthState, TelemetryItem

class SignalPhase(str, Enum):
    RED = "RED"
    YELLOW = "YELLOW"
    GREEN = "GREEN"
    UNKNOWN = "UNKNOWN"

class ApproachMovement(BaseModel):
    direction: str = Field(description="NB, SB, EB, WB")
    bearing: float = Field(ge=0, le=360)
    green_prob: float = Field(ge=0, le=1)

class TrafficSignalItem(BaseModel):
    id: str
    name: str
    intersection_name: str
    latitude: float
    longitude: float
    jurisdiction: str = "City of Arlington"
    cycle_length_sec: int = 90
    current_phase: SignalPhase = SignalPhase.GREEN
    seconds_remaining_in_phase: Optional[int] = None
    truth_state: TruthState = TruthState.PREDICTED
    confidence: float = Field(ge=0.0, le=1.0)
    approaches: List[ApproachMovement] = []

class SignalArrivalAdvice(BaseModel):
    signal_id: str
    intersection_name: str
    distance_meters: float
    eta_seconds: float
    predicted_phase: SignalPhase
    advice_text: str
    truth_state: TruthState
    confidence: float
