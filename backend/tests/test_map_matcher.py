from app.services.routing.map_matcher import map_matcher

def test_map_matcher_snapping_on_route():
    # Route along Arlington Division St
    route_geom = {
        "type": "LineString",
        "coordinates": [
            [-97.1150, 32.7397],
            [-97.1065, 32.7398],
            [-97.0984, 32.7399]
        ]
    }

    # Point very close (10 meters north of segment)
    gps_point = [-97.1100, 32.73985]

    result = map_matcher.snap_to_route(gps_point, route_geom)
    assert result.is_off_route is False
    assert result.distance_to_road_meters < 40.0
    assert result.confidence >= 0.8
    assert len(result.snapped_coordinate) == 2

def test_map_matcher_off_route_detection():
    route_geom = {
        "type": "LineString",
        "coordinates": [
            [-97.1150, 32.7397],
            [-97.1065, 32.7398],
            [-97.0984, 32.7399]
        ]
    }

    # Point far off (300 meters away)
    gps_point = [-97.1100, 32.7430]

    result = map_matcher.snap_to_route(gps_point, route_geom)
    assert result.is_off_route is True
    assert result.distance_to_road_meters > 40.0
