from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.models.routing import (
    RouteRequest, MapMatchRequest, MapMatchResult,
    RerouteEvaluationRequest, RerouteEvaluationResult
)
from app.models.envelope import LiveDataEnvelope
from app.services.providers.routing_adapters import dynamic_routing_adapter
from app.services.routing.map_matcher import map_matcher
from app.services.routing.reroute_evaluator import reroute_evaluator

router = APIRouter()

@router.post("/route", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
async def compute_routes(request: RouteRequest):
    """
    Computes primary and alternative driving routes across Arlington using live routing engines.
    Returns ranked route envelopes with utility scores across the 5 profiles.
    """
    route_envelopes = await dynamic_routing_adapter.compute_live_routes(request)
    if not route_envelopes:
        raise HTTPException(
            status_code=503,
            detail="Unable to compute live routes between specified coordinates in Arlington."
        )
    return route_envelopes

@router.post("/map-matching", response_model=MapMatchResult)
def match_gps_coordinate(request: MapMatchRequest):
    """
    Snaps raw GPS coordinate to route centerline, calculates bearing, and detects off-route deviation.
    """
    geom = request.active_route_geometry or {"coordinates": []}
    return map_matcher.snap_to_route(
        coordinate=request.coordinate,
        route_geometry=geom
    )

@router.post("/reroute/evaluate", response_model=RerouteEvaluationResult)
async def evaluate_reroute(request: RerouteEvaluationRequest):
    """
    Evaluates vehicle deviation and automatically generates a recalculated route if off-route (>40m).
    """
    return await reroute_evaluator.evaluate(request)
