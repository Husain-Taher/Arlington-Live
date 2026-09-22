import logging
from typing import Dict, Any, Optional
from app.models.routing import (
    RerouteEvaluationRequest, RerouteEvaluationResult, RouteRequest
)
from app.services.routing.map_matcher import map_matcher
from app.services.providers.routing_adapters import dynamic_routing_adapter

logger = logging.getLogger(__name__)

class RerouteEvaluator:
    """
    Evaluates vehicle location along active route.
    If vehicle deviates off-route (> 40m), automatically recalculates new route from current location.
    """
    @classmethod
    async def evaluate(cls, req: RerouteEvaluationRequest) -> RerouteEvaluationResult:
        match_result = map_matcher.snap_to_route(
            coordinate=req.current_location,
            route_geometry=req.active_route_geometry
        )

        if not match_result.is_off_route:
            return RerouteEvaluationResult(
                should_reroute=False,
                off_route_distance_meters=match_result.distance_to_road_meters,
                reason="Vehicle on track along active route"
            )

        # Vehicle is off-route! Trigger automatic recalculation
        logger.info(
            f"Vehicle off-route by {match_result.distance_to_road_meters}m. Calculating fresh route."
        )

        new_route_req = RouteRequest(
            origin=match_result.snapped_coordinate,
            destination=req.destination,
            profile=req.profile
        )

        envelopes = await dynamic_routing_adapter.compute_live_routes(new_route_req)
        new_route_payload = envelopes[0].model_dump() if envelopes else None

        return RerouteEvaluationResult(
            should_reroute=True,
            off_route_distance_meters=match_result.distance_to_road_meters,
            reason=f"Vehicle deviated by {match_result.distance_to_road_meters} meters from route.",
            recalculated_route=new_route_payload
        )

reroute_evaluator = RerouteEvaluator()
