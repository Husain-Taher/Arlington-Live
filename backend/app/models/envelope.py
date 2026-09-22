from enum import Enum
from datetime import datetime, timezone
from typing import Generic, TypeVar, Optional, Dict, Any
from pydantic import BaseModel, Field

class DataState(str, Enum):
    LIVE = "LIVE"                  # Received seconds ago from direct sensor / telemetry
    OBSERVED = "OBSERVED"          # Direct observation recorded in spatial DB
    SYNCHRONIZED = "SYNCHRONIZED"  # Authoritative source synced via periodic worker
    PREDICTED = "PREDICTED"        # Machine learning inference or statistical projection
    STALE = "STALE"                # Information exceeds maximum allowed staleness

T = TypeVar("T")

class SourceMetadata(BaseModel):
    provider: str = Field(description="e.g. arlington_gis, osm_overpass, osrm, planetary_computer")
    source_id: Optional[str] = Field(None, description="Upstream entity identifier")
    layer_name: Optional[str] = None
    url: Optional[str] = None

class LiveDataEnvelope(BaseModel, Generic[T]):
    """
    Standard Live Data Contract:
    Every runtime fact carries source provenance, timestamps, confidence, and 5-state status.
    """
    entity_id: str
    entity_type: str = Field(description="traffic_signal, route, place, corridor, imagery")
    geometry: Optional[Dict[str, Any]] = Field(None, description="GeoJSON geometry or point dict")
    value: T
    source: SourceMetadata
    observed_at: datetime
    received_at: datetime
    expires_at: datetime
    confidence: float = Field(ge=0.0, le=1.0)
    status: DataState

    def is_stale(self) -> bool:
        now = datetime.now(timezone.utc)
        exp = self.expires_at if self.expires_at.tzinfo else self.expires_at.replace(tzinfo=timezone.utc)
        return now > exp
