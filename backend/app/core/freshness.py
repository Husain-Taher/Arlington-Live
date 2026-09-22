from datetime import datetime, timezone, timedelta
from typing import TypeVar, Optional, Dict, Any
from app.models.envelope import LiveDataEnvelope, SourceMetadata, DataState

T = TypeVar("T")

class FreshnessEngine:
    """
    Evaluates observed timestamps against data-type specific staleness thresholds.
    Ensures stale data is never mislabeled as live or synchronized.
    """
    # Default maximum staleness allowances per domain
    STALENESS_THRESHOLDS_SEC = {
        "gps": 10,                 # GPS location ages after 10s
        "traffic_speed": 45,       # Traffic speeds age after 45s
        "signal_phase": 30,        # SPaT / phase state ages after 30s
        "signal_infrastructure": 86400, # City GIS signal locations synced daily (24h)
        "route_geometry": 120,     # Active route geometry recalculated if older than 2 min
        "places": 604800,          # POIs / places valid for 7 days
        "satellite": 2592000,      # Imagery valid for 30 days
    }

    @classmethod
    def wrap(
        cls,
        entity_id: str,
        entity_type: str,
        value: T,
        source_provider: str,
        source_id: Optional[str] = None,
        observed_at: Optional[datetime] = None,
        geometry: Optional[Dict[str, Any]] = None,
        confidence: float = 0.95,
        target_state: DataState = DataState.LIVE,
        custom_ttl_sec: Optional[int] = None
    ) -> LiveDataEnvelope[T]:
        now = datetime.now(timezone.utc)
        obs = observed_at or now
        if not obs.tzinfo:
            obs = obs.replace(tzinfo=timezone.utc)

        ttl = custom_ttl_sec or cls.STALENESS_THRESHOLDS_SEC.get(entity_type, 300)
        expires = obs + timedelta(seconds=ttl)

        # Check if already aged past TTL
        current_state = target_state
        if now > expires and target_state in (DataState.LIVE, DataState.OBSERVED, DataState.SYNCHRONIZED):
            current_state = DataState.STALE

        return LiveDataEnvelope[T](
            entity_id=entity_id,
            entity_type=entity_type,
            geometry=geometry,
            value=value,
            source=SourceMetadata(
                provider=source_provider,
                source_id=source_id
            ),
            observed_at=obs,
            received_at=now,
            expires_at=expires,
            confidence=round(confidence, 2),
            status=current_state
        )

freshness_engine = FreshnessEngine()
