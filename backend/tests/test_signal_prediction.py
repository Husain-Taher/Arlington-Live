from datetime import datetime
from app.services.signals.predictor import SignalPredictor
from app.models.signal import SignalPhase

def test_signal_phase_prediction():
    now = datetime(2026, 9, 19, 12, 0, 0)
    phase, secs_remaining, conf, probs = SignalPredictor.predict_phase_at_time(
        cycle_length_sec=90,
        timestamp=now
    )

    assert phase in (SignalPhase.GREEN, SignalPhase.YELLOW, SignalPhase.RED)
    assert secs_remaining > 0
    assert 0.5 <= conf <= 1.0
    assert "green" in probs
    assert "red" in probs

def test_signal_arrival_advice():
    advice = SignalPredictor.calculate_arrival_advice(
        signal_id="SIG-ARL-001",
        intersection_name="Cooper St / UTA Blvd",
        distance_meters=200,
        speed_mps=12.0,
        cycle_length_sec=90
    )

    assert advice.signal_id == "SIG-ARL-001"
    assert advice.eta_seconds > 0
    assert advice.predicted_phase in (SignalPhase.GREEN, SignalPhase.YELLOW, SignalPhase.RED)
    assert len(advice.advice_text) > 0
    assert advice.truth_state.value == "PREDICTED"
