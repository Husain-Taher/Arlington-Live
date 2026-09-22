from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class BuildingValue(BaseModel):
    name: str = Field(description="Landmark or building name")
    height_meters: float = Field(default=15.0, description="Building height in meters")
    min_height_meters: float = Field(default=0.0, description="Building base height in meters")
    levels: int = Field(default=3, description="Estimated story count")
    category: str = Field(default="commercial", description="stadium, university, civic, commercial, entertainment, industrial")
    address: Optional[str] = None
    footprint_area_sqm: Optional[float] = None
    landmark_id: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = Field(default="🏛️", description="Emoji or icon identifier")
    photo_url: Optional[str] = Field(default=None, description="Authentic photo of the landmark")
    capacity: Optional[str] = Field(default=None, description="Seating or visitor capacity")
    architectural_style: Optional[str] = Field(default=None, description="Architectural style or structural feature")
    center_coord: Optional[List[float]] = Field(default=None, description="[lng, lat] centroid for landmark badge")

class BuildingQuery(BaseModel):
    category: Optional[str] = None
    limit: int = Field(default=100, ge=1, le=500)
    bbox: Optional[List[float]] = Field(default=None, description="[min_lng, min_lat, max_lng, max_lat]")
