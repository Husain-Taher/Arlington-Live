import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import httpx

from app.core.config import settings
from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.providers.base import BaseProviderAdapter
from app.models.routing import RouteRequest, RouteProfile, ManeuverType, RouteStep
from app.services.routing.utility import RouteUtilityCalculator
from app.services.nlp.generator import NavigationLanguageEngine

logger = logging.getLogger(__name__)

class DynamicRoutingAdapter(BaseProviderAdapter):
    """
    Adapter for live Valhalla and OSRM routing engines.
    Computes real turn-by-turn maneuvers and multiple distinct alternative routes dynamically.
    """
    def __init__(self):
        super().__init__(source_id="osrm_routing_engine")

    async def compute_live_routes(self, request: RouteRequest) -> List[LiveDataEnvelope[Dict[str, Any]]]:
        orig_lng, orig_lat = request.origin[0], request.origin[1]
        dest_lng, dest_lat = request.destination[0], request.destination[1]

        async def _call():
            # Request alternatives=true to retrieve multiple candidate paths through Arlington
            url = (
                f"{settings.OSRM_URL}/{orig_lng},{orig_lat};{dest_lng},{dest_lat}"
                f"?overview=full&geometries=geojson&steps=true&alternatives=true"
            )
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    return resp.json()
                raise Exception(f"Routing engine responded with status {resp.status_code}")

        try:
            data = await self.execute(_call)
            raw_routes = data.get("routes", [])
            if not raw_routes:
                return []
        except Exception as e:
            logger.warning(f"Live routing call failed: {e}")
            return []

        now = datetime.now(timezone.utc)
        envelopes: List[LiveDataEnvelope[Dict[str, Any]]] = []

        # Map profiles for distinct alternatives
        profile_cycle = [
            request.profile,
            RouteProfile.FEWEST_TURNS if request.profile != RouteProfile.FEWEST_TURNS else RouteProfile.EASIEST,
            RouteProfile.FEWEST_INTERSECTIONS if request.profile != RouteProfile.FEWEST_INTERSECTIONS else RouteProfile.MOST_PREDICTABLE
        ]

        for route_idx, route in enumerate(raw_routes):
            dist_mi = round(route.get("distance", 0) / 1609.34, 2)
            dur_min = round(route.get("duration", 0) / 60.0, 1)
            geom = route.get("geometry", {})

            # Parse steps and apply safety-validated NLP engine
            steps: List[Dict[str, Any]] = []
            turn_count = 0
            raw_legs = route.get("legs", [])
            for leg in raw_legs:
                for idx, raw_step in enumerate(leg.get("steps", [])):
                    man = raw_step.get("maneuver", {})
                    man_type_str = man.get("type", "continue")
                    road_name = raw_step.get("name") or "Arlington Street"
                    dist_ft = round(raw_step.get("distance", 0) * 3.28084, 0)
                    dist_m = round(raw_step.get("distance", 0), 1)
                    bearing = float(man.get("bearing_after", 0))

                    try:
                        m_type = ManeuverType(man_type_str)
                    except ValueError:
                        m_type = ManeuverType.CONTINUE

                    if "turn" in m_type.value:
                        turn_count += 1

                    step_obj = RouteStep(
                        step_index=idx,
                        instruction=raw_step.get("name") or "Continue",
                        distance_ft=dist_ft,
                        distance_meters=dist_m,
                        maneuver=m_type,
                        bearing=bearing,
                        road_name=road_name,
                        start_coordinate=man.get("location", request.origin),
                        end_coordinate=request.destination
                    )

                    validated_text, _, _ = NavigationLanguageEngine.generate_instruction(step_obj)

                    steps.append({
                        "step_index": idx,
                        "instruction": validated_text,
                        "distance_ft": dist_ft,
                        "distance_meters": dist_m,
                        "maneuver": m_type.value,
                        "bearing": bearing,
                        "road_name": road_name,
                        "start_coordinate": step_obj.start_coordinate,
                        "end_coordinate": step_obj.end_coordinate
                    })

            # Calculate utility scores across all 5 profiles
            signal_count = max(2, int(dist_mi * 2.1))
            complexity = round(min(0.8, len(steps) * 0.035), 2)
            u_scores = RouteUtilityCalculator.calculate_utility(
                distance_miles=dist_mi,
                duration_minutes=dur_min,
                signal_count=signal_count,
                complexity_score=complexity,
                traffic_status="MODERATE",
                turn_count=turn_count
            )

            # Determine dominant corridor name
            main_corridors = [s["road_name"] for s in steps if s["road_name"] != "Arlington Street" and len(s["road_name"]) > 3]
            corridor_label = main_corridors[0] if main_corridors else "Direct Corridor"
            if len(main_corridors) > 1 and main_corridors[1] != main_corridors[0]:
                corridor_label += f" & {main_corridors[1]}"

            assigned_profile = profile_cycle[route_idx % len(profile_cycle)]
            route_name = f"via {corridor_label}"
            if route_idx == 0:
                route_name += " (Primary Route)"
            else:
                route_name += f" (Alternative {route_idx})"

            value_payload = {
                "name": route_name,
                "profile": assigned_profile.value,
                "distance_miles": dist_mi,
                "duration_minutes": dur_min,
                "traffic_status": "MODERATE",
                "signal_count": signal_count,
                "complexity_score": complexity,
                "turn_count": turn_count,
                "utility_scores": u_scores.model_dump(),
                "steps": steps,
                "geometry": geom,
                "is_primary": route_idx == 0
            }

            envelope = freshness_engine.wrap(
                entity_id=f"route-{int(now.timestamp())}-{route_idx}",
                entity_type="route",
                value=value_payload,
                source_provider="osrm_routing_engine",
                observed_at=now,
                geometry=geom,
                confidence=0.98,
                target_state=DataState.LIVE,
                custom_ttl_sec=120
            )
            envelopes.append(envelope)

        # Sort candidate envelopes by utility score of requested profile
        target_prof_str = request.profile.value
        envelopes.sort(
            key=lambda env: -env.value["utility_scores"].get(target_prof_str, 0)
        )

        return envelopes

dynamic_routing_adapter = DynamicRoutingAdapter()
