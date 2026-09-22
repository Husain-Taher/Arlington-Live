import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import httpx
from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.providers.base import BaseProviderAdapter

logger = logging.getLogger(__name__)

class OSMNominatimAdapter(BaseProviderAdapter):
    """
    Adapter for OpenStreetMap Nominatim Geocoding API.
    Scoped strictly to Arlington, Texas bounding box.
    """
    ENDPOINT = "https://nominatim.openstreetmap.org/search"
    ARLINGTON_VIEWBOX = "-97.23,32.83,-96.99,32.61" # left,top,right,bottom

    def __init__(self):
        super().__init__(source_id="osm_nominatim")

    async def search_places(self, query: str, limit: int = 8) -> List[LiveDataEnvelope[Dict[str, Any]]]:
        if not query.strip():
            return []

        async def _call():
            params = {
                "q": f"{query}, Arlington, TX",
                "format": "jsonv2",
                "addressdetails": 1,
                "limit": limit,
                "viewbox": self.ARLINGTON_VIEWBOX,
                "bounded": 1
            }
            headers = {
                "User-Agent": "ArlingtonLiveNavigation/1.0 (contact: support@arlingtonlive.local)"
            }
            async with httpx.AsyncClient(timeout=3.5) as client:
                resp = await client.get(self.ENDPOINT, params=params, headers=headers)
                if resp.status_code == 200:
                    return resp.json()
                raise Exception(f"OSM Nominatim status {resp.status_code}")

        try:
            results = await self.execute(_call)
        except Exception as e:
            logger.info(f"OSM live search unavailable ({e}).")
            results = []

        envelopes: List[LiveDataEnvelope[Dict[str, Any]]] = []
        now = datetime.now(timezone.utc)

        for item in results:
            osm_id = str(item.get("osm_id", "osm-unknown"))
            lat = float(item.get("lat", 32.7357))
            lon = float(item.get("lon", -97.1081))
            name = item.get("name") or item.get("display_name", "").split(",")[0]
            category = item.get("category") or item.get("type") or "place"

            geom = {
                "type": "Point",
                "coordinates": [lon, lat]
            }

            envelope = freshness_engine.wrap(
                entity_id=f"osm-{osm_id}",
                entity_type="place",
                value={
                    "name": name,
                    "display_name": item.get("display_name", ""),
                    "category": category,
                    "osm_type": item.get("osm_type"),
                    "importance": item.get("importance", 0.5)
                },
                source_provider="osm_nominatim",
                source_id=osm_id,
                observed_at=now,
                geometry=geom,
                confidence=0.95,
                target_state=DataState.LIVE,
                custom_ttl_sec=86400 # 24 hours TTL for search results
            )
            envelopes.append(envelope)

        return envelopes

osm_adapter = OSMNominatimAdapter()
