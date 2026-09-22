import math
from typing import List, Dict, Any, Tuple, Optional
from shapely.geometry import Point, LineString
from app.models.routing import MapMatchResult

class MapMatcher:
    """
    High-performance geometric map-matching engine.
    Snaps noisy GPS points to route centerlines, computes bearing, and checks off-route deviation.
    """
    OFF_ROUTE_THRESHOLD_METERS = 40.0

    @staticmethod
    def lat_lng_distance_meters(c1: List[float], c2: List[float]) -> float:
        """Haversine distance between [lng1, lat1] and [lng2, lat2] in meters."""
        lon1, lat1 = c1[0], c1[1]
        lon2, lat2 = c2[0], c2[1]
        r = 6371000.0 # Earth radius in meters
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return r * c

    @classmethod
    def calculate_bearing(cls, c1: List[float], c2: List[float]) -> float:
        lon1, lat1 = math.radians(c1[0]), math.radians(c1[1])
        lon2, lat2 = math.radians(c2[0]), math.radians(c2[1])
        dlon = lon2 - lon1
        y = math.sin(dlon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        initial_bearing = math.atan2(y, x)
        initial_bearing = math.degrees(initial_bearing)
        return round((initial_bearing + 360) % 360, 1)

    @classmethod
    def snap_to_route(
        cls,
        coordinate: List[float], # [lng, lat]
        route_geometry: Dict[str, Any], # GeoJSON LineString
        default_road_name: str = "Arlington Road"
    ) -> MapMatchResult:
        coords = route_geometry.get("coordinates", [])
        if len(coords) < 2:
            return MapMatchResult(
                snapped_coordinate=coordinate,
                distance_to_road_meters=0.0,
                bearing=0.0,
                road_name=default_road_name,
                is_off_route=False,
                confidence=0.9
            )

        line = LineString(coords)
        point = Point(coordinate[0], coordinate[1])

        # Project point onto line
        projected_dist = line.project(point)
        snapped_point = line.interpolate(projected_dist)
        snapped_coord = [round(snapped_point.x, 6), round(snapped_point.y, 6)]

        # Distance from raw point to snapped point in meters
        distance_meters = round(cls.lat_lng_distance_meters(coordinate, snapped_coord), 1)

        # Calculate bearing of the segment where point landed
        # Find the segment index
        best_bearing = 0.0
        min_seg_dist = float("inf")
        for i in range(len(coords) - 1):
            seg = LineString([coords[i], coords[i+1]])
            d = seg.distance(point)
            if d < min_seg_dist:
                min_seg_dist = d
                best_bearing = cls.calculate_bearing(coords[i], coords[i+1])

        is_off = distance_meters > cls.OFF_ROUTE_THRESHOLD_METERS
        confidence = max(0.5, round(1.0 - min(0.5, distance_meters / 100.0), 2))

        return MapMatchResult(
            snapped_coordinate=snapped_coord,
            distance_to_road_meters=distance_meters,
            bearing=best_bearing,
            road_name=default_road_name,
            is_off_route=is_off,
            confidence=confidence
        )

map_matcher = MapMatcher()
