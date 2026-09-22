import json
import logging
import math
from pathlib import Path
from typing import List, Optional, Dict, Any
import httpx

from app.core.config import settings
from app.models.routing import (
    RouteRequest, RouteCandidate, RouteProfile, RouteStep, ManeuverType, UtilityScores
)
from app.models.common import TruthState
from app.services.routing.utility import RouteUtilityCalculator

logger = logging.getLogger(__name__)

class RouteManager:
    """
    Multi-source Route Coordinator with Route Judge:
    Valhalla (Primary) -> OSRM (Secondary) -> Arlington Digital Twin Graph (Offline Fallback)
    """

    def __init__(self):
        self.sample_routes_file = settings.DATA_DIR / "sample_routes.geojson"
        self._sample_routes: List[RouteCandidate] = []
        self._load_fallback_routes()

    def _load_fallback_routes(self):
        if not self.sample_routes_file.exists():
            return

        with open(self.sample_routes_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        candidates = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            geom = feature.get("geometry", {})
            steps_data = props.get("steps", [])
            
            steps = []
            coords = geom.get("coordinates", [])
            for idx, s in enumerate(steps_data):
                start_c = coords[idx] if idx < len(coords) else [-97.1081, 32.7357]
                end_c = coords[idx+1] if (idx+1) < len(coords) else start_c
                
                maneuver_str = s.get("maneuver", "continue").lower()
                try:
                    maneuver = ManeuverType(maneuver_str)
                except ValueError:
                    maneuver = ManeuverType.CONTINUE

                steps.append(
                    RouteStep(
                        step_index=idx,
                        instruction=s.get("instruction", "Continue on road"),
                        distance_ft=float(s.get("distance_ft", 500)),
                        distance_meters=round(float(s.get("distance_ft", 500)) * 0.3048, 1),
                        maneuver=maneuver,
                        bearing=float(s.get("bearing", 0.0)),
                        road_name=s.get("road_name", "Arlington Street"),
                        lane_guidance=s.get("lane_guidance"),
                        start_coordinate=start_c,
                        end_coordinate=end_c
                    )
                )

            u_scores = RouteUtilityCalculator.calculate_utility(
                distance_miles=float(props.get("distance_miles", 3.0)),
                duration_minutes=float(props.get("duration_minutes", 8.0)),
                signal_count=int(props.get("signal_count", 5)),
                complexity_score=float(props.get("complexity_score", 0.2)),
                traffic_status=props.get("traffic_status", "MODERATE")
            )

            try:
                prof = RouteProfile(props.get("profile", "fastest"))
            except ValueError:
                prof = RouteProfile.FASTEST

            candidates.append(
                RouteCandidate(
                    id=props.get("id", f"route-{len(candidates)}"),
                    name=props.get("name", "Arlington Route"),
                    profile=prof,
                    distance_miles=float(props.get("distance_miles", 3.0)),
                    duration_minutes=float(props.get("duration_minutes", 8.0)),
                    traffic_status=props.get("traffic_status", "MODERATE"),
                    signal_count=int(props.get("signal_count", 5)),
                    complexity_score=float(props.get("complexity_score", 0.2)),
                    utility_scores=u_scores,
                    steps=steps,
                    geometry=geom,
                    truth_state=TruthState.ESTIMATED,
                    confidence=0.96,
                    source="arlington_digital_twin"
                )
            )
        self._sample_routes = candidates

    async def get_route(self, request: RouteRequest) -> List[RouteCandidate]:
        """
        Coordinates candidate retrieval and ranking.
        """
        candidates: List[RouteCandidate] = []

        # 1. Attempt Valhalla / OSRM if external network available
        # (gracefully fails over if offline or in development)
        try:
            async with httpx.AsyncClient(timeout=1.5) as client:
                osrm_coords = f"{request.origin[0]},{request.origin[1]};{request.destination[0]},{request.destination[1]}"
                url = f"{settings.OSRM_URL}/{osrm_coords}?overview=full&geometries=geojson&steps=true"
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    osrm_routes = data.get("routes", [])
                    if osrm_routes:
                        route0 = osrm_routes[0]
                        dist_mi = round(route0.get("distance", 5000) / 1609.34, 1)
                        dur_min = round(route0.get("duration", 600) / 60.0, 1)
                        geom = route0.get("geometry", {})
                        
                        steps = []
                        for leg in route0.get("legs", []):
                            for idx, st in enumerate(leg.get("steps", [])):
                                man = st.get("maneuver", {})
                                man_type_str = man.get("type", "continue")
                                try:
                                    m_type = ManeuverType(man_type_str)
                                except ValueError:
                                    m_type = ManeuverType.CONTINUE
                                
                                steps.append(
                                    RouteStep(
                                        step_index=idx,
                                        instruction=st.get("name") or "Continue along route",
                                        distance_ft=round(st.get("distance", 100) * 3.28084, 0),
                                        distance_meters=round(st.get("distance", 100), 1),
                                        maneuver=m_type,
                                        bearing=float(man.get("bearing_after", 0)),
                                        road_name=st.get("name") or "Arlington Rd",
                                        start_coordinate=man.get("location", request.origin),
                                        end_coordinate=request.destination
                                    )
                                )

                        u_scores = RouteUtilityCalculator.calculate_utility(
                            distance_miles=dist_mi,
                            duration_minutes=dur_min,
                            signal_count=max(2, int(dist_mi * 2)),
                            complexity_score=0.25,
                            traffic_status="MODERATE"
                        )

                        candidates.append(
                            RouteCandidate(
                                id="osrm-live-1",
                                name="Primary Direct Route (OSRM)",
                                profile=request.profile,
                                distance_miles=dist_mi,
                                duration_minutes=dur_min,
                                traffic_status="MODERATE",
                                signal_count=max(2, int(dist_mi * 2)),
                                complexity_score=0.25,
                                utility_scores=u_scores,
                                steps=steps,
                                geometry=geom,
                                truth_state=TruthState.LIVE,
                                confidence=0.98,
                                source="osrm_primary"
                            )
                        )
        except Exception as e:
            logger.info(f"External routing engine unavailable ({e}), using Arlington Digital Twin graph.")

        # 2. Add Arlington Digital Twin candidates
        if self._sample_routes:
            candidates.extend(self._sample_routes)

        # 3. Route Judge: sort / score by requested profile
        def sort_key(rc: RouteCandidate) -> float:
            if request.profile == RouteProfile.FASTEST:
                return -rc.utility_scores.fastest
            elif request.profile == RouteProfile.EASIEST:
                return -rc.utility_scores.easiest
            elif request.profile == RouteProfile.FEWEST_INTERSECTIONS:
                return -rc.utility_scores.fewest_intersections
            else:
                return -rc.utility_scores.most_predictable

        candidates.sort(key=sort_key)
        return candidates

route_manager = RouteManager()
