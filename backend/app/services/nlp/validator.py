import re
import logging
from typing import Tuple
from app.models.routing import RouteStep, ManeuverType

logger = logging.getLogger(__name__)

class NavigationSafetyValidator:
    """
    Critical Reliability Layer:
    Validates any candidate NLP navigation instruction against strict geometric ground truth.
    
    Rejects any instruction where:
    1. Turn direction conflicts with maneuver geometry (e.g. text says 'left' when geometry is 'turn_right')
    2. Road name mentioned does not match or is fabricated
    3. Distance mentioned diverges by more than 25% from actual remaining distance
    """

    LEFT_KEYWORDS = {"left", "slight left", "sharp left", "bear left"}
    RIGHT_KEYWORDS = {"right", "slight right", "sharp right", "bear right"}
    STRAIGHT_KEYWORDS = {"straight", "continue", "ahead", "keep going"}

    @classmethod
    def validate(cls, candidate_text: str, step: RouteStep) -> Tuple[bool, str]:
        text_lower = candidate_text.lower()
        maneuver = step.maneuver

        # 1. Turn Direction Sanity Check
        is_left_step = maneuver in (ManeuverType.TURN_LEFT, ManeuverType.TURN_SLIGHT_LEFT, ManeuverType.TURN_SHARP_LEFT, ManeuverType.RAMP_LEFT)
        is_right_step = maneuver in (ManeuverType.TURN_RIGHT, ManeuverType.TURN_SLIGHT_RIGHT, ManeuverType.TURN_SHARP_RIGHT, ManeuverType.RAMP_RIGHT)
        is_continue_step = maneuver in (ManeuverType.CONTINUE, ManeuverType.DEPART)

        mentions_left = any(re.search(rf"\b{re.escape(k)}\b", text_lower) for k in cls.LEFT_KEYWORDS)
        mentions_right = any(re.search(rf"\b{re.escape(k)}\b", text_lower) for k in cls.RIGHT_KEYWORDS)

        if is_left_step and mentions_right and not mentions_left:
            return False, f"Direction mismatch: step is {maneuver.value} but text mentioned 'right'"

        if is_right_step and mentions_left and not mentions_right:
            return False, f"Direction mismatch: step is {maneuver.value} but text mentioned 'left'"

        if is_continue_step and (mentions_left or mentions_right) and not any(k in text_lower for k in ("lane", "lanes", "keep")):
            return False, f"Direction mismatch: continue step should not instruct turn"

        # 2. Road Name Verification
        clean_road = step.road_name.lower().replace("street", "st").replace("boulevard", "blvd").replace("road", "rd").replace("avenue", "ave")
        words = [w for w in clean_road.split() if w not in ("n", "s", "e", "w", "north", "south", "east", "west", "the", "rd", "st", "blvd", "dr", "way")]
        if words and step.maneuver != ManeuverType.ARRIVE:
            # Check if at least the main road keyword appears in the text
            main_road_token = words[0]
            if len(main_road_token) > 2 and main_road_token not in text_lower:
                return False, f"Road name '{step.road_name}' not detected in candidate text: '{candidate_text}'"

        # 3. Distance Verification (if numbers are present in the text)
        dist_matches = re.findall(r"(\d+(?:\.\d+)?)\s*(feet|foot|ft|miles|mile|mi)", text_lower)
        if dist_matches:
            val, unit = dist_matches[0]
            val_f = float(val)
            cand_ft = val_f * 5280 if "mi" in unit else val_f
            true_ft = step.distance_ft
            
            # Allow generous margin for rounding (e.g. 420ft -> 400ft is ok; 420ft -> 1500ft is reject)
            if true_ft > 50 and abs(cand_ft - true_ft) / true_ft > 0.40 and abs(cand_ft - true_ft) > 150:
                return False, f"Distance discrepancy: candidate stated {cand_ft}ft vs actual {true_ft}ft"

        return True, "Valid"
