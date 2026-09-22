from fastapi import APIRouter, Query
from typing import List, Dict, Any, Optional
from app.models.envelope import LiveDataEnvelope
from app.services.providers.osm_provider import osm_adapter

router = APIRouter()

@router.get("/search", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
@router.get("/places/search", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
async def search_places(
    q: str = Query(..., min_length=1, description="Search destination (e.g. AT&T Stadium, UTA, Levitt)")
):
    """
    Live geocoding and POI search via OpenStreetMap Nominatim scoped to Arlington, Texas.
    Every place returned is wrapped in a LiveDataEnvelope with OSM provenance.
    """
    return await osm_adapter.search_places(query=q)
