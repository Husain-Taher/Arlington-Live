from app.core.registry import source_registry

def test_registry_contains_core_sources():
    sources = source_registry.list_sources()
    source_ids = {s.id for s in sources}

    assert "arlington_gis_transportation" in source_ids
    assert "osm_nominatim" in source_ids
    assert "osrm_routing_engine" in source_ids
    assert "planetary_computer_stac" in source_ids
    assert "signal_prediction_model" in source_ids

def test_registry_records_success_and_latency():
    source_registry.record_success("arlington_gis_transportation", latency_ms=142)
    src = source_registry.get_source("arlington_gis_transportation")
    assert src is not None
    assert src.last_latency_ms == 142
    assert src.last_success is not None
