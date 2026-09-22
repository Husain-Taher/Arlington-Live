import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import httpx

from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.providers.base import BaseProviderAdapter

logger = logging.getLogger(__name__)

class PlanetaryComputerSTACAdapter(BaseProviderAdapter):
    """
    Adapter for Microsoft Planetary Computer STAC API.
    Retrieves satellite and aerial imagery metadata for Arlington bounding box.
    """
    STAC_SEARCH_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
    ARLINGTON_BBOX = [-97.23, 32.61, -96.99, 32.83]

    def __init__(self):
        super().__init__(source_id="planetary_computer_stac")

    async def get_latest_imagery(self) -> List[LiveDataEnvelope[Dict[str, Any]]]:
        async def _call():
            payload = {
                "bbox": self.ARLINGTON_BBOX,
                "collections": ["sentinel-2-l2a"],
                "limit": 3,
                "sortby": [{"field": "properties.datetime", "direction": "desc"}]
            }
            async with httpx.AsyncClient(timeout=4.0) as client:
                resp = await client.post(self.STAC_SEARCH_URL, json=payload)
                if resp.status_code == 200:
                    return resp.json().get("features", [])
                raise Exception(f"STAC API returned status {resp.status_code}")

        try:
            stac_features = await self.execute(_call)
        except Exception as e:
            logger.info(f"Planetary Computer STAC search unavailable ({e}).")
            stac_features = []

        now = datetime.now(timezone.utc)
        envelopes = []

        for feat in stac_features:
            props = feat.get("properties", {})
            feat_id = feat.get("id", "imagery-1")
            dt_str = props.get("datetime")
            obs_date = datetime.fromisoformat(dt_str.replace("Z", "+00:00")) if dt_str else now

            assets = feat.get("assets", {})
            rendered_preview = assets.get("rendered_preview", {}).get("href") or assets.get("thumbnail", {}).get("href")

            envelopes.append(
                freshness_engine.wrap(
                    entity_id=feat_id,
                    entity_type="imagery",
                    value={
                        "title": f"Sentinel-2 Arlington Pass ({obs_date.strftime('%Y-%m-%d')})",
                        "collection": "sentinel-2-l2a",
                        "cloud_cover": props.get("eo:cloud_cover", 0.0),
                        "preview_url": rendered_preview,
                        "platform": props.get("platform", "Sentinel-2"),
                        "assets_available": list(assets.keys())
                    },
                    source_provider="planetary_computer_stac",
                    source_id=feat_id,
                    observed_at=obs_date,
                    geometry=feat.get("geometry"),
                    confidence=0.99,
                    target_state=DataState.OBSERVED, # Satellite is OBSERVED
                    custom_ttl_sec=2592000 # 30 days
                )
            )

        return envelopes

stac_adapter = PlanetaryComputerSTACAdapter()
