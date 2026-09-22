import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_get_buildings_envelopes():
    response = client.get("/api/v1/buildings")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 10

    first = data[0]
    assert "entity_id" in first
    assert first["entity_type"] == "building_footprint"
    assert first["status"] == "SYNCHRONIZED"
    assert first["confidence"] >= 0.9
    assert "geometry" in first
    assert first["geometry"]["type"] == "Polygon"
    assert "value" in first
    assert "height_meters" in first["value"]
    assert first["value"]["height_meters"] > 0

def test_get_buildings_geojson():
    response = client.get("/api/v1/buildings/geojson")
    assert response.status_code == 200
    fc = response.json()
    assert fc["type"] == "FeatureCollection"
    assert "features" in fc
    assert len(fc["features"]) >= 10

    first_feat = fc["features"][0]
    assert first_feat["type"] == "Feature"
    assert first_feat["geometry"]["type"] == "Polygon"
    props = first_feat["properties"]
    assert "height_meters" in props
    assert "min_height_meters" in props
    assert "name" in props
    assert "category" in props

def test_get_building_by_id():
    response = client.get("/api/v1/buildings/BLD-ARL-ATT")
    assert response.status_code == 200
    data = response.json()
    assert data["entity_id"] == "BLD-ARL-ATT"
    assert data["value"]["name"] == "AT&T Stadium"
    assert data["value"]["height_meters"] == 91.0
    assert data["value"]["category"] == "stadium"

def test_get_building_not_found():
    response = client.get("/api/v1/buildings/BLD-NONEXISTENT")
    assert response.status_code == 404

def test_buildings_category_filter():
    response = client.get("/api/v1/buildings?category=stadium")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    for bld in data:
        assert bld["value"]["category"] == "stadium"
