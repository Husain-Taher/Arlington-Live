from typing import List, Optional
from pydantic import BaseModel
from app.models.common import TruthState

class PlaceItem(BaseModel):
    id: str
    name: str
    category: str
    address: str
    description: str
    coordinates: List[float] # [lng, lat]
    distance_miles: Optional[float] = None
    detour_minutes: Optional[float] = None
    truth_state: TruthState = TruthState.LIVE
    confidence: float = 0.99
    source: str = "arlington_gis_osm"

class SearchResponse(BaseModel):
    query: str
    category: Optional[str] = None
    count: int
    results: List[PlaceItem]
