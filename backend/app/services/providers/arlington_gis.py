import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import httpx
from pathlib import Path

from app.core.config import settings
from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.providers.base import BaseProviderAdapter
from app.services.signals.predictor import SignalPredictor

logger = logging.getLogger(__name__)

class ArlingtonGISAdapter(BaseProviderAdapter):
    """
    Adapter for City of Arlington Open Data Transportation GIS service.
    Queries the live ArcGIS REST FeatureServer.
    """
    ENDPOINT = "https://arlingtontx.maps.arcgis.com/arcgis/rest/services/Open_Data/od_Transportation_Layers/FeatureServer/0/query"

    def __init__(self):
        super().__init__(source_id="arlington_gis_transportation")
        self.local_sync_cache = settings.DATA_DIR / "signals_sample.geojson"
        self._last_sync_time: Optional[datetime] = None

    async def fetch_live_transportation_features(self) -> List[Dict[str, Any]]:
        """
        Queries live ArcGIS REST service for current transportation layer features.
        """
        async def _call():
            params = {
                "where": "1=1",
                "outFields": "*",
                "f": "geojson",
                "resultRecordCount": "50"
            }
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.get(self.ENDPOINT, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("features", [])
                raise Exception(f"ArcGIS REST status {resp.status_code}")

        try:
            features = await self.execute(_call)
            self._last_sync_time = datetime.now(timezone.utc)
            return features
        except Exception as e:
            logger.info(f"ArcGIS live query unavailable ({e}), using locally synchronized store.")
            return self._load_local_synced_features()

    def _load_local_synced_features(self) -> List[Dict[str, Any]]:
        if not self.local_sync_cache.exists():
            return []
        with open(self.local_sync_cache, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("features", [])

    async def get_signals(self) -> List[LiveDataEnvelope[Dict[str, Any]]]:
        """
        Normalizes transportation features into canonical LiveDataEnvelopes.
        Distinguishes SYNCHRONIZED signal infrastructure from PREDICTED timing.
        """
        raw_features = await self.fetch_live_transportation_features()
        envelopes: List[LiveDataEnvelope[Dict[str, Any]]] = []
        now = datetime.now(timezone.utc)

        for idx, feat in enumerate(raw_features):
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            coords = geom.get("coordinates", [-97.1081, 32.7357])

            sig_id = str(props.get("id") or props.get("OBJECTID") or f"SIG-{idx}")
            name = props.get("name") or props.get("LOCATION") or "Arlington Traffic Signal"
            cycle = int(props.get("cycle_length_sec", 90))

            # Calculate ML phase prediction
            phase, secs_left, conf, probs = SignalPredictor.predict_phase_at_time(
                cycle_length_sec=cycle,
                timestamp=now,
                base_offset_sec=idx * 17
            )

            envelope = freshness_engine.wrap(
                entity_id=sig_id,
                entity_type="traffic_signal",
                value={
                    "name": name,
                    "intersection_name": props.get("intersection_name", name),
                    "cycle_length_sec": cycle,
                    "predicted_phase": phase.value,
                    "predicted_seconds_remaining": secs_left,
                    "phase_probabilities": probs,
                    "jurisdiction": props.get("jurisdiction", "City of Arlington"),
                    "approaches": props.get("approaches", [])
                },
                source_provider="arlington_gis",
                source_id=sig_id,
                observed_at=self._last_sync_time or now,
                geometry=geom,
                confidence=conf,
                target_state=DataState.PREDICTED, # Signal timing is PREDICTED
                custom_ttl_sec=30 # Cycle prediction expires every 30s
            )
            envelopes.append(envelope)

        return envelopes

arlington_gis_adapter = ArlingtonGISAdapter()
