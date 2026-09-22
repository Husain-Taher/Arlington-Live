from datetime import datetime, timezone
from typing import Dict, List, Optional
from app.models.sources import DataSourceInfo, SourcePriority
from app.core.circuit_breaker import CircuitBreaker

class DataSourceRegistry:
    """
    Central authoritative catalog of all data sources in Arlington Live.
    Tracks live health, sync status, latency, and circuit breaker state.
    """
    def __init__(self):
        self._sources: Dict[str, DataSourceInfo] = {}
        self._breakers: Dict[str, CircuitBreaker] = {}
        self._init_default_sources()

    def _init_default_sources(self):
        definitions = [
            DataSourceInfo(
                id="arlington_gis_transportation",
                name="City of Arlington Open Data Transportation GIS",
                provider="City of Arlington / ArcGIS Hub",
                endpoint="https://arlingtontx.maps.arcgis.com/arcgis/rest/services/Open_Data/od_Transportation_Layers/FeatureServer",
                authentication_type="NONE",
                update_frequency_sec=86400,
                expected_latency_ms=350,
                maximum_staleness_sec=172800,
                priority=SourcePriority.HIGH,
                reliability_score=0.98,
                geographic_coverage="Arlington, TX"
            ),
            DataSourceInfo(
                id="osm_nominatim",
                name="OpenStreetMap Nominatim Geocoder",
                provider="OpenStreetMap Foundation",
                endpoint="https://nominatim.openstreetmap.org/search",
                authentication_type="USER_AGENT",
                update_frequency_sec=604800,
                expected_latency_ms=250,
                maximum_staleness_sec=1209600,
                priority=SourcePriority.MEDIUM,
                reliability_score=0.96,
                geographic_coverage="Arlington, TX & Global"
            ),
            DataSourceInfo(
                id="osrm_routing_engine",
                name="OSRM Dynamic Driving Router",
                provider="Project OSRM / Valhalla Cluster",
                endpoint="https://router.project-osrm.org/route/v1/driving",
                authentication_type="NONE",
                update_frequency_sec=60,
                expected_latency_ms=180,
                maximum_staleness_sec=300,
                priority=SourcePriority.CRITICAL,
                reliability_score=0.99,
                geographic_coverage="North America / Texas"
            ),
            DataSourceInfo(
                id="planetary_computer_stac",
                name="Microsoft Planetary Computer STAC Catalog",
                provider="Microsoft AI for Earth",
                endpoint="https://planetarycomputer.microsoft.com/api/stac/v1",
                authentication_type="NONE",
                update_frequency_sec=2592000,
                expected_latency_ms=450,
                maximum_staleness_sec=7776000,
                priority=SourcePriority.LOW,
                reliability_score=0.97,
                geographic_coverage="Global / NAIP Aerial & Sentinel-2"
            ),
            DataSourceInfo(
                id="signal_prediction_model",
                name="Arlington Signal Phase Inference Model",
                provider="Arlington Live In-Memory Cycle Predictor",
                endpoint="local://models/signals/cycle_predictor_v1",
                authentication_type="INTERNAL",
                update_frequency_sec=1,
                expected_latency_ms=5,
                maximum_staleness_sec=10,
                priority=SourcePriority.HIGH,
                reliability_score=0.92,
                geographic_coverage="City of Arlington Signalized Intersections"
            ),
            DataSourceInfo(
                id="arlington_gis_building_footprints",
                name="City of Arlington GIS 3D Building Footprints & Digital Twin",
                provider="City of Arlington Open Data / OSM Overpass",
                endpoint="https://arlingtontx.maps.arcgis.com/arcgis/rest/services/Open_Data/od_Building_Footprints/FeatureServer",
                authentication_type="NONE",
                update_frequency_sec=2592000,
                expected_latency_ms=120,
                maximum_staleness_sec=5184000,
                priority=SourcePriority.MEDIUM,
                reliability_score=0.98,
                geographic_coverage="Arlington, TX Municipal Boundary"
            )
        ]

        for s in definitions:
            self._sources[s.id] = s
            self._breakers[s.id] = CircuitBreaker(name=s.id)

    def get_source(self, source_id: str) -> Optional[DataSourceInfo]:
        return self._sources.get(source_id)

    def list_sources(self) -> List[DataSourceInfo]:
        # Sync circuit breaker state into info models
        for sid, src in self._sources.items():
            if sid in self._breakers:
                src.circuit_state = self._breakers[sid].state.value
        return list(self._sources.values())

    def record_success(self, source_id: str, latency_ms: int):
        now = datetime.now(timezone.utc)
        src = self._sources.get(source_id)
        if src:
            src.last_success = now
            src.last_sync = now
            src.last_latency_ms = latency_ms
            src.reliability_score = min(1.0, src.reliability_score + 0.01)
        if source_id in self._breakers:
            self._breakers[source_id].record_success()

    def record_failure(self, source_id: str):
        now = datetime.now(timezone.utc)
        src = self._sources.get(source_id)
        if src:
            src.last_failure = now
            src.error_count += 1
            src.reliability_score = max(0.5, src.reliability_score - 0.05)
        if source_id in self._breakers:
            self._breakers[source_id].record_failure()

    def get_breaker(self, source_id: str) -> CircuitBreaker:
        if source_id not in self._breakers:
            self._breakers[source_id] = CircuitBreaker(name=source_id)
        return self._breakers[source_id]

source_registry = DataSourceRegistry()
