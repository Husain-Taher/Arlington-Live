from datetime import datetime, timezone, timedelta
from app.core.freshness import FreshnessEngine
from app.models.envelope import DataState

def test_freshness_engine_live_wrapping():
    envelope = FreshnessEngine.wrap(
        entity_id="sig-live-1",
        entity_type="traffic_signal",
        value={"phase": "GREEN"},
        source_provider="arlington_gis",
        target_state=DataState.PREDICTED,
        custom_ttl_sec=30
    )

    assert envelope.status == DataState.PREDICTED
    assert envelope.expires_at > envelope.observed_at
    assert envelope.confidence > 0

def test_freshness_engine_degrades_stale_data():
    past_time = datetime.now(timezone.utc) - timedelta(seconds=120)

    envelope = FreshnessEngine.wrap(
        entity_id="traffic-corridor-1",
        entity_type="traffic_speed",
        value={"speed": 40},
        source_provider="traffic_mesh",
        observed_at=past_time,
        target_state=DataState.LIVE,
        custom_ttl_sec=45 # TTL was 45s, 120s has passed
    )

    # State degraded to STALE because elapsed > TTL
    assert envelope.status == DataState.STALE
    assert envelope.is_stale() is True
