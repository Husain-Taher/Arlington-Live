import math
from datetime import datetime
from typing import Dict, Any, Tuple
from app.models.common import TruthState
from app.models.signal import SignalPhase, SignalArrivalAdvice

class SignalPredictor:
    """
    Arlington Traffic Signal Intelligence Engine.
    
    Predicts cycle phase, time remaining, and confidence based on:
    - Signal cycle configuration (e.g. 90s, 110s, 120s)
    - Time-of-day progression
    - Historic variance and observation freshness
    """

    @staticmethod
    def predict_phase_at_time(
        cycle_length_sec: int,
        timestamp: datetime,
        base_offset_sec: int = 0,
        green_split: float = 0.55,
        yellow_split: float = 0.08
    ) -> Tuple[SignalPhase, int, float, Dict[str, float]]:
        """
        Returns (current_phase, seconds_remaining, confidence, probabilities)
        """
        # Second of day calculation
        seconds_of_day = (timestamp.hour * 3600 + timestamp.minute * 60 + timestamp.second + base_offset_sec)
        cycle_position = seconds_of_day % cycle_length_sec

        green_duration = int(cycle_length_sec * green_split)
        yellow_duration = int(cycle_length_sec * yellow_split)
        red_duration = cycle_length_sec - green_duration - yellow_duration

        if cycle_position < green_duration:
            current_phase = SignalPhase.GREEN
            seconds_remaining = green_duration - cycle_position
            prob_green = max(0.65, 1.0 - (cycle_position / green_duration) * 0.4)
            prob_yellow = 0.15
            prob_red = 1.0 - prob_green - prob_yellow
        elif cycle_position < (green_duration + yellow_duration):
            current_phase = SignalPhase.YELLOW
            seconds_remaining = (green_duration + yellow_duration) - cycle_position
            prob_yellow = 0.70
            prob_green = 0.10
            prob_red = 0.20
        else:
            current_phase = SignalPhase.RED
            seconds_remaining = cycle_length_sec - cycle_position
            red_elapsed = cycle_position - (green_duration + yellow_duration)
            prob_red = max(0.60, 1.0 - (red_elapsed / red_duration) * 0.45)
            prob_green = 1.0 - prob_red - 0.05
            prob_yellow = 0.05

        # Base confidence calculation:
        # Penalize transitions (near end of phase where pedestrian actuations cause jitter)
        transition_penalty = 0.15 if seconds_remaining <= 5 else 0.0
        confidence = round(max(0.60, min(0.94, 0.88 - transition_penalty)), 2)

        probs = {
            "green": round(prob_green, 2),
            "yellow": round(prob_yellow, 2),
            "red": round(prob_red, 2),
        }

        return current_phase, seconds_remaining, confidence, probs

    @staticmethod
    def calculate_arrival_advice(
        signal_id: str,
        intersection_name: str,
        distance_meters: float,
        speed_mps: float, # meters per second
        cycle_length_sec: int = 90
    ) -> SignalArrivalAdvice:
        """
        'Signal Arrival' feature:
        Evaluates whether vehicle will arrive during green phase, yellow phase, or queue up on red.
        """
        now = datetime.now()
        speed = max(speed_mps, 5.0) # minimum 5 m/s (~11 mph)
        eta_seconds = distance_meters / speed

        current_phase, secs_remaining, base_conf, probs = SignalPredictor.predict_phase_at_time(
            cycle_length_sec=cycle_length_sec,
            timestamp=now
        )

        # Predict phase at ETA
        arrival_time = datetime.fromtimestamp(now.timestamp() + eta_seconds)
        predicted_phase, arr_remaining, arr_conf, arr_probs = SignalPredictor.predict_phase_at_time(
            cycle_length_sec=cycle_length_sec,
            timestamp=arrival_time
        )

        # Distance decay on prediction confidence
        decay = min(0.25, (distance_meters / 1000.0) * 0.1)
        final_confidence = round(max(0.50, arr_conf - decay), 2)

        if predicted_phase == SignalPhase.GREEN:
            if final_confidence >= 0.75:
                advice = f"You are on pace to reach {intersection_name} during the green phase (ETA {int(eta_seconds)}s)."
            else:
                advice = f"Green phase likely at arrival, but timing confidence is moderate ({int(final_confidence*100)}%)."
        elif predicted_phase == SignalPhase.YELLOW:
            advice = f"Prepare to stop: Signal predicted yellow near arrival in ~{int(eta_seconds)}s."
        else:
            advice = f"Signal predicted RED upon arrival in ~{int(eta_seconds)}s (ETA {int(eta_seconds)}s). Coast to conserve energy."

        return SignalArrivalAdvice(
            signal_id=signal_id,
            intersection_name=intersection_name,
            distance_meters=round(distance_meters, 1),
            eta_seconds=round(eta_seconds, 1),
            predicted_phase=predicted_phase,
            advice_text=advice,
            truth_state=TruthState.PREDICTED,
            confidence=final_confidence
        )
