import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_multi_route_alternatives_endpoint():
    payload = {
        "origin": [-97.1147, 32.7297],       # UTA
        "destination": [-97.0928, 32.7473],  # AT&T Stadium
        "profile": "fastest"
    }

    response = client.post("/api/v1/route", json=payload)
    assert response.status_code == 200
    envelopes = response.json()
    assert len(envelopes) >= 1

    # Check 5 profiles utility scores exist on every route
    for env in envelopes:
        u_scores = env["value"]["utility_scores"]
        assert "fastest" in u_scores
        assert "easiest" in u_scores
        assert "fewest_turns" in u_scores
        assert "fewest_intersections" in u_scores
        assert "most_predictable" in u_scores

def test_map_matching_endpoint():
    payload = {
        "coordinate": [-97.1100, 32.7398],
        "active_route_geometry": {
            "type": "LineString",
            "coordinates": [
                [-97.1150, 32.7397],
                [-97.0984, 32.7399]
            ]
        }
    }

    response = client.post("/api/v1/map-matching", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_off_route"] is False
    assert data["distance_to_road_meters"] >= 0
