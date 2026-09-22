import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["contract"] == "canonical_live_data_envelope_v1"

def test_list_sources():
    response = client.get("/api/v1/sources")
    assert response.status_code == 200
    sources = response.json()
    assert len(sources) >= 4
    for src in sources:
        assert "provider" in src
        assert "circuit_state" in src

def test_list_signals_envelope():
    response = client.get("/api/v1/signals")
    assert response.status_code == 200
    envelopes = response.json()
    assert len(envelopes) >= 1
    env0 = envelopes[0]
    assert "entity_id" in env0
    assert "source" in env0
    assert "observed_at" in env0
    assert "status" in env0
    assert env0["status"] in ("LIVE", "OBSERVED", "SYNCHRONIZED", "PREDICTED", "STALE")

def test_traffic_envelope():
    response = client.get("/api/v1/traffic")
    assert response.status_code == 200
    envelopes = response.json()
    assert len(envelopes) >= 1
    assert envelopes[0]["entity_type"] == "traffic_speed"
    assert envelopes[0]["status"] == "OBSERVED"

def test_search_places_live_envelope():
    response = client.get("/api/v1/places/search?q=cowboys")
    # OSM Nominatim live or mock envelope
    assert response.status_code == 200
    envelopes = response.json()
    assert isinstance(envelopes, list)

def test_compute_route_envelope():
    payload = {
        "origin": [-97.1147, 32.7297],
        "destination": [-97.0928, 32.7473],
        "profile": "fastest"
    }
    response = client.post("/api/v1/route", json=payload)
    assert response.status_code == 200
    envelopes = response.json()
    assert len(envelopes) >= 1
    assert envelopes[0]["entity_type"] == "route"
    assert "geometry" in envelopes[0]
    assert envelopes[0]["value"]["distance_miles"] > 0
