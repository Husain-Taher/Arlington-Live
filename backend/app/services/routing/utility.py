from app.models.routing import UtilityScores

class RouteUtilityCalculator:
    """
    Computes holistic route utility across 5 profiles:
    - fastest: prioritizes minimum duration
    - easiest: minimizes complexity, highway merges, rapid lane changes
    - fewest_turns: maximizes straight segments
    - fewest_intersections: minimizes signal delays
    - most_predictable: avoids high-variance corridors
    """

    @staticmethod
    def calculate_utility(
        distance_miles: float,
        duration_minutes: float,
        signal_count: int,
        complexity_score: float, # 0.0 to 1.0
        traffic_status: str,      # LIGHT, MODERATE, HEAVY
        turn_count: int = 4
    ) -> UtilityScores:
        traffic_penalty = {"LIGHT": 0, "MODERATE": 10, "HEAVY": 25}.get(traffic_status.upper(), 10)

        # Fastest: duration is primary
        fastest_score = max(45.0, 100.0 - (duration_minutes * 3.5) - (traffic_penalty * 0.4))

        # Easiest: penalizes turns and high complexity
        easiest_score = max(40.0, 100.0 - (complexity_score * 45.0) - (turn_count * 3.0))

        # Fewest turns: explicitly penalizes turn count
        fewest_turns_score = max(35.0, 100.0 - (turn_count * 7.5) - (complexity_score * 15.0))

        # Fewest intersections: heavily penalizes signal count
        fewest_intersections_score = max(40.0, 100.0 - (signal_count * 4.5) - (complexity_score * 10.0))

        # Most predictable: penalizes traffic volatility and high signal counts
        predictable_score = max(45.0, 100.0 - (traffic_penalty * 1.5) - (signal_count * 1.2))

        return UtilityScores(
            fastest=round(min(99.0, fastest_score), 1),
            easiest=round(min(99.0, easiest_score), 1),
            fewest_turns=round(min(99.0, fewest_turns_score), 1),
            fewest_intersections=round(min(99.0, fewest_intersections_score), 1),
            most_predictable=round(min(99.0, predictable_score), 1)
        )
