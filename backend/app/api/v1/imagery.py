from fastapi import APIRouter
from typing import List, Dict, Any
from app.models.envelope import LiveDataEnvelope
from app.services.providers.imagery_stac import stac_adapter

router = APIRouter()

@router.get("/imagery", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
async def get_arlington_imagery():
    """
    Returns latest satellite/aerial imagery metadata for Arlington, TX from Planetary Computer STAC.
    """
    return await stac_adapter.get_latest_imagery()

@router.get("/imagery/tiles")
def get_satellite_tiles_config():
    """
    Returns raster tile source configuration for high-resolution satellite imagery.
    """
    return {
        "type": "raster",
        "tiles": [
            "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        ],
        "tileSize": 256,
        "attribution": "Esri, Maxar, Earthstar Geographics, and the GIS User Community",
        "maxzoom": 19
    }
