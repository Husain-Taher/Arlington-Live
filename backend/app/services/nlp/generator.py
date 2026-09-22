import logging
from typing import Dict, Any, Tuple
from app.models.routing import RouteStep, ManeuverType
from app.services.nlp.semantics import ManeuverSemantics
from app.services.nlp.validator import NavigationSafetyValidator

logger = logging.getLogger(__name__)

class NavigationLanguageEngine:
    """
    Generates natural, cognitive-load-reduced voice and text guidance.
    Every single prompt is verified against ground-truth geometry by NavigationSafetyValidator.
    """

    @classmethod
    def generate_instruction(cls, step: RouteStep) -> Tuple[str, bool, str]:
        """
        Returns (instruction_text, was_validated, rationale)
        """
        sem = ManeuverSemantics.extract(step)
        action = sem["action"]
        dist = sem["distance_str"]
        road = sem["road_name"]
        lane = sem.get("lane_guidance")

        # Natural composition
        if action == "arrive":
            candidate = f"Arrive at {road}. Destination is on your right."
        elif action == "depart":
            candidate = f"Head onto {road} for {dist}."
        elif "turn_left" in action:
            if lane:
                candidate = f"{lane}. Turn left onto {road} in {dist}."
            else:
                candidate = f"Turn left onto {road} in {dist}."
        elif "turn_right" in action:
            if lane:
                candidate = f"{lane}. Turn right onto {road} in {dist}."
            else:
                candidate = f"Turn right onto {road} in {dist}."
        else:
            if lane:
                candidate = f"{lane}. Continue on {road} for {dist}."
            else:
                candidate = f"Continue on {road} for {dist}."

        # Pass through the Safety Validator
        is_valid, reason = NavigationSafetyValidator.validate(candidate, step)
        
        if is_valid:
            return candidate, True, "Passed geometric safety validation"
        else:
            logger.warning(f"SAFETY VALIDATOR REJECTED instruction '{candidate}': {reason}. Enforcing fallback.")
            # Deterministic safe fallback template
            fallback = f"{step.maneuver.value.replace('_', ' ').title()} onto {step.road_name}."
            return fallback, False, f"Fallback enforced: {reason}"
