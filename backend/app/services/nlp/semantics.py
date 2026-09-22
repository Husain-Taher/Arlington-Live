from typing import Dict, Any, Optional
from app.models.routing import RouteStep, ManeuverType

class ManeuverSemantics:
    """
    Extracts structured navigation semantics from raw geometric route steps.
    """
    @staticmethod
    def extract(step: RouteStep) -> Dict[str, Any]:
        maneuver = step.maneuver
        action = maneuver.value
        
        # Human friendly distance formatting
        if step.distance_ft >= 5280:
            miles = round(step.distance_ft / 5280.0, 1)
            dist_str = f"{miles} miles"
        elif step.distance_ft >= 1000:
            dist_str = f"{int(round(step.distance_ft, -2))} feet"
        else:
            dist_str = f"{int(round(step.distance_ft, -1))} feet"

        return {
            "action": action,
            "road_name": step.road_name,
            "distance_ft": step.distance_ft,
            "distance_str": dist_str,
            "bearing": step.bearing,
            "lane_guidance": step.lane_guidance,
            "is_arrival": maneuver == ManeuverType.ARRIVE,
            "is_departure": maneuver == ManeuverType.DEPART
        }
