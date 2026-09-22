from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class SourcePriority(str, Enum):
    CRITICAL = "CRITICAL" # Safety-critical (e.g. route, road geometry)
    HIGH = "HIGH"         # Traffic, signals
    MEDIUM = "MEDIUM"     # Places, POIs
    LOW = "LOW"           # Imagery, background layers

class DataSourceInfo(BaseModel):
    id: str
    name: str
    provider: str
    endpoint: str
    authentication_type: str = "NONE" # NONE, API_KEY, OAUTH, SIGNED_TOKEN
    update_frequency_sec: int
    expected_latency_ms: int
    maximum_staleness_sec: int
    priority: SourcePriority
    reliability_score: float = Field(ge=0.0, le=1.0, default=1.0)
    geographic_coverage: str = "Arlington, TX"
    enabled: bool = True
    last_success: Optional[datetime] = None
    last_failure: Optional[datetime] = None
    last_sync: Optional[datetime] = None
    last_latency_ms: Optional[int] = None
    error_count: int = 0
    circuit_state: str = "CLOSED" # CLOSED, OPEN, HALF_OPEN
