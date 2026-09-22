from enum import Enum
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from app.models.common import TruthState

class RouteProfile(str, Enum):
    FASTEST = "fastest"
    EASIEST = "easiest"
    FEWEST_TURNS = "fewest_turns"
    FEWEST_INTERSECTIONS = "fewest_intersections"
    MOST_PREDICTABLE = "most_predictable"

class ManeuverType(str, Enum):
    DEPART = "depart"
    CONTINUE = "continue"
    TURN_SLIGHT_LEFT = "turn_slight_left"
    TURN_LEFT = "turn_left"
    TURN_SHARP_LEFT = "turn_sharp_left"
    TURN_SLIGHT_RIGHT = "turn_slight_right"
    TURN_RIGHT = "turn_right"
    TURN_SHARP_RIGHT = "turn_sharp_right"
    U_TURN = "u_turn"
    RAMP_LEFT = "ramp_left"
    RAMP_RIGHT = "ramp_right"
    MERGE = "merge"
    ARRIVE = "arrive"

class RouteStep(BaseModel):
    step_index: int
    instruction: str
    distance_ft: float
    distance_meters: float
    maneuver: ManeuverType
    bearing: float
    road_name: str
    lane_guidance: Optional[str] = None
    start_coordinate: List[float] # [lng, lat]
    end_coordinate: List[float]   # [lng, lat]

class UtilityScores(BaseModel):
    fastest: float = Field(ge=0, le=100)
    easiest: float = Field(ge=0, le=100)
    fewest_turns: float = Field(ge=0, le=100)
    fewest_intersections: float = Field(ge=0, le=100)
    most_predictable: float = Field(ge=0, le=100)

class RouteCandidate(BaseModel):
    id: str
    name: str
    profile: RouteProfile
    distance_miles: float
    duration_minutes: float
    traffic_status: str
    signal_count: int
    complexity_score: float
    utility_scores: UtilityScores
    steps: List[RouteStep]
    geometry: Dict[str, Any] # GeoJSON LineString
    truth_state: TruthState = TruthState.LIVE
    confidence: float = 0.98
    source: str = "osrm_routing_engine"

class RouteRequest(BaseModel):
    origin: List[float] = Field(description="[lng, lat]")
    destination: List[float] = Field(description="[lng, lat]")
    profile: RouteProfile = RouteProfile.FASTEST
    avoid_highways: bool = False

class MapMatchRequest(BaseModel):
    coordinate: List[float] = Field(description="[lng, lat]")
    heading: Optional[float] = 0.0
    active_route_geometry: Optional[Dict[str, Any]] = None

class MapMatchResult(BaseModel):
    snapped_coordinate: List[float]
    distance_to_road_meters: float
    bearing: float
    road_name: str
    is_off_route: bool
    confidence: float

class RerouteEvaluationRequest(BaseModel):
    current_location: List[float]
    destination: List[float]
    active_route_geometry: Dict[str, Any]
    profile: RouteProfile = RouteProfile.FASTEST

class RerouteEvaluationResult(BaseModel):
    should_reroute: bool
    off_route_distance_meters: float
    reason: Optional[str] = None
    recalculated_route: Optional[Dict[str, Any]] = None
