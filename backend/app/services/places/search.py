import json
import logging
import math
from typing import List, Optional
from app.core.config import settings
from app.models.places import PlaceItem, SearchResponse
from app.models.common import TruthState

logger = logging.getLogger(__name__)

class PlaceSearchService:
    """
    Search experience for Arlington landmarks, entertainment destinations,
    universities, hospitals, and parks with detour calculations.
    """
    def __init__(self):
        self.landmarks_file = settings.DATA_DIR / "landmarks.geojson"
        self._places: List[PlaceItem] = []
        self._load_landmarks()

    def _load_landmarks(self):
        if not self.landmarks_file.exists():
            return
        
        with open(self.landmarks_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        places = []
        for feat in data.get("features", []):
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            coords = geom.get("coordinates", [-97.1081, 32.7357])

            places.append(
                PlaceItem(
                    id=props.get("id", "place-1"),
                    name=props.get("name", "Arlington Place"),
                    category=props.get("category", "general"),
                    address=props.get("address", "Arlington, TX"),
                    description=props.get("description", ""),
                    coordinates=coords,
                    truth_state=TruthState.LIVE,
                    confidence=0.99,
                    source="arlington_gis_open_data"
                )
            )
        self._places = places

    def search(
        self,
        query: str,
        category: Optional[str] = None,
        origin: Optional[List[float]] = None
    ) -> SearchResponse:
        q = query.lower().strip()
        matched: List[PlaceItem] = []

        for p in self._places:
            if category and category.lower() not in p.category.lower():
                continue

            # Text relevance match
            text_match = (
                q in p.name.lower() or
                q in p.description.lower() or
                q in p.address.lower() or
                q in p.category.lower() or
                any(q in kw for kw in ["cowboys", "rangers", "uta", "stadium", "mall", "park", "hospital"] if q)
            )

            if not q or text_match:
                # Compute distance if origin is provided
                dist_miles = None
                detour_min = None
                if origin and len(origin) == 2:
                    # Haversine distance
                    dlat = math.radians(p.coordinates[1] - origin[1])
                    dlng = math.radians(p.coordinates[0] - origin[0])
                    a = math.sin(dlat/2)**2 + math.cos(math.radians(origin[1])) * math.cos(math.radians(p.coordinates[1])) * math.sin(dlng/2)**2
                    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                    dist_miles = round(3959.0 * c, 1) # miles
                    detour_min = round(dist_miles * 2.2, 1)

                item = p.model_copy()
                item.distance_miles = dist_miles
                item.detour_minutes = detour_min
                matched.append(item)

        if origin:
            matched.sort(key=lambda x: x.distance_miles or 999.0)

        return SearchResponse(
            query=query,
            category=category,
            count=len(matched),
            results=matched
        )

place_search = PlaceSearchService()
