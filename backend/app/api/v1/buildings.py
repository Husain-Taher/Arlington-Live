from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional, Dict, Any
from app.models.envelope import LiveDataEnvelope
from app.models.building import BuildingValue, BuildingQuery
from app.services.providers.buildings_provider import building_provider
from app.core.registry import source_registry

router = APIRouter()

@router.get("", response_model=List[LiveDataEnvelope[BuildingValue]])
def get_buildings(
    category: Optional[str] = Query(None, description="Filter by building category (stadium, university, civic, commercial, entertainment, industrial)"),
    limit: int = Query(100, ge=1, le=500, description="Max buildings to return")
):
    """
    Returns 3D Building Footprints & Digital Twin Landmarks for Arlington, TX.
    Encapsulated in canonical LiveDataEnvelope with provenance and height metrics.
    """
    query = BuildingQuery(category=category, limit=limit)
    envelopes = building_provider.get_buildings(query)
    source_registry.record_success("arlington_gis_building_footprints", latency_ms=18)
    return envelopes

@router.get("/geojson")
def get_buildings_geojson(
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(100, ge=1, le=500)
) -> Dict[str, Any]:
    """
    Returns MapLibre GL compatible GeoJSON FeatureCollection with 3D extrusion properties:
    - height_meters: Extrusion roof height
    - min_height_meters: Extrusion base height
    - name, category, levels, address
    """
    query = BuildingQuery(category=category, limit=limit)
    fc = building_provider.get_geojson(query)
    source_registry.record_success("arlington_gis_building_footprints", latency_ms=15)
    return fc

@router.get("/{building_id}", response_model=LiveDataEnvelope[BuildingValue])
def get_building_by_id(building_id: str):
    """
    Returns full LiveDataEnvelope for a specific Arlington building/landmark by ID.
    """
    bld = building_provider.get_building_by_id(building_id)
    if not bld:
        raise HTTPException(status_code=404, detail=f"Building '{building_id}' not found in Arlington digital twin")
    return bld
