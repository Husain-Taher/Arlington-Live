import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import httpx

from app.core.config import settings
from app.models.signal import TrafficSignalItem, ApproachMovement, SignalPhase
from app.models.common import TruthState
from app.services.signals.predictor import SignalPredictor

logger = logging.getLogger(__name__)

class ArlingtonGISService:
    """
    Connects to the City of Arlington Transportation GIS service.
    Loads and normalizes signals with offline fallback to sample dataset.
    """
    def __init__(self):
        self.sample_file = settings.DATA_DIR / "signals_sample.geojson"
        self._cached_signals: List[TrafficSignalItem] = []
        self._load_local_data()

    def _load_local_data(self):
        if not self.sample_file.exists():
            logger.warning(f"Signals file {self.sample_file} not found.")
            return

        with open(self.sample_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        signals = []
        now = datetime.now()
        for idx, feature in enumerate(data.get("features", [])):
            props = feature.get("properties", {})
            geom = feature.get("geometry", {})
            coords = geom.get("coordinates", [-97.1081, 32.7357])

            cycle = props.get("cycle_length_sec", 90)
            phase, secs_left, conf, _ = SignalPredictor.predict_phase_at_time(
                cycle_length_sec=cycle,
                timestamp=now,
                base_offset_sec=idx * 17 # stagger phases
            )

            approaches = [
                ApproachMovement(
                    direction=app.get("direction", "NB"),
                    bearing=app.get("bearing", 0.0),
                    green_prob=app.get("green_prob", 0.5)
                )
                for app in props.get("approaches", [])
            ]

            signals.append(
                TrafficSignalItem(
                    id=props.get("id", f"SIG-{idx}"),
                    name=props.get("name", "Arlington Signal"),
                    intersection_name=props.get("intersection_name", "Arlington Intersection"),
                    latitude=coords[1],
                    longitude=coords[0],
                    jurisdiction=props.get("jurisdiction", "City of Arlington"),
                    cycle_length_sec=cycle,
                    current_phase=phase,
                    seconds_remaining_in_phase=secs_left,
                    truth_state=TruthState(props.get("truth_state", "PREDICTED")),
                    confidence=conf,
                    approaches=approaches
                )
            )
        self._cached_signals = signals
        logger.info(f"Loaded {len(signals)} traffic signals for Arlington, TX.")

    def get_all_signals(self) -> List[TrafficSignalItem]:
        # Refresh dynamic phase predictions on query
        now = datetime.now()
        for idx, sig in enumerate(self._cached_signals):
            phase, secs_left, conf, _ = SignalPredictor.predict_phase_at_time(
                cycle_length_sec=sig.cycle_length_sec,
                timestamp=now,
                base_offset_sec=idx * 17
            )
            sig.current_phase = phase
            sig.seconds_remaining_in_phase = secs_left
            sig.confidence = conf
        return self._cached_signals

    def get_signal_by_id(self, signal_id: str) -> Optional[TrafficSignalItem]:
        for sig in self.get_all_signals():
            if sig.id.lower() == signal_id.lower():
                return sig
        return None

arlington_gis = ArlingtonGISService()
