from enum import Enum
from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel, Field
from datetime import datetime

class TruthState(str, Enum):
    LIVE = "LIVE"                  # Authoritative, directly observed / SPaT feed
    ESTIMATED = "ESTIMATED"        # Calculated from recent observation / nearby telemetry
    PREDICTED = "PREDICTED"        # Statistical or ML model inference
    UNKNOWN = "UNKNOWN"            # Fallback or unavailable

T = TypeVar("T")

class TelemetryItem(BaseModel, Generic[T]):
    """Every piece of state in Arlington Live carries source and truth state classification."""
    value: T
    truth_state: TruthState
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score between 0 and 1")
    source: str = Field(description="Originating source e.g. arlington_gis, spat_feed, ml_cycle_model, valhalla")
    observed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    detail: Optional[str] = None

class Coordinate(BaseModel):
    lng: float
    lat: float

class BoundingBox(BaseModel):
    min_lng: float
    min_lat: float
    max_lng: float
    max_lat: float
