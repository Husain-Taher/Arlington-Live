from datetime import datetime, timezone, timedelta
from app.models.envelope import LiveDataEnvelope, SourceMetadata, DataState

def test_envelope_creation_and_fields():
    now = datetime.now(timezone.utc)
    expires = now + timedelta(seconds=60)

    envelope = LiveDataEnvelope[dict](
        entity_id="sig-test-1",
        entity_type="traffic_signal",
        geometry={"type": "Point", "coordinates": [-97.108, 32.735]},
        value={"state": "GREEN"},
        source=SourceMetadata(provider="arlington_gis", source_id="123"),
        observed_at=now,
        received_at=now,
        expires_at=expires,
        confidence=0.95,
        status=DataState.PREDICTED
    )

    assert envelope.entity_id == "sig-test-1"
    assert envelope.source.provider == "arlington_gis"
    assert envelope.status == DataState.PREDICTED
    assert envelope.is_stale() is False

def test_envelope_staleness_detection():
    past = datetime.now(timezone.utc) - timedelta(seconds=120)
    expired = datetime.now(timezone.utc) - timedelta(seconds=60)

    envelope = LiveDataEnvelope[dict](
        entity_id="traffic-1",
        entity_type="traffic_speed",
        value={"speed_mph": 35},
        source=SourceMetadata(provider="arlington_traffic"),
        observed_at=past,
        received_at=past,
        expires_at=expired,
        confidence=0.8,
        status=DataState.LIVE
    )

    assert envelope.is_stale() is True
