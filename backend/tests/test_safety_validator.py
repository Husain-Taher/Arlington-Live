import pytest
from app.models.routing import RouteStep, ManeuverType
from app.services.nlp.validator import NavigationSafetyValidator

def test_safety_validator_accepts_valid_instruction():
    step = RouteStep(
        step_index=0,
        instruction="Turn left onto N Collins St",
        distance_ft=400,
        distance_meters=121.9,
        maneuver=ManeuverType.TURN_LEFT,
        bearing=0.0,
        road_name="N Collins St",
        start_coordinate=[-97.0984, 32.7399],
        end_coordinate=[-97.0983, 32.7485]
    )

    valid, reason = NavigationSafetyValidator.validate("Turn left onto Collins St in 400 feet.", step)
    assert valid is True
    assert "Valid" in reason

def test_safety_validator_rejects_direction_mismatch():
    step = RouteStep(
        step_index=0,
        instruction="Turn left onto N Collins St",
        distance_ft=400,
        distance_meters=121.9,
        maneuver=ManeuverType.TURN_LEFT,
        bearing=0.0,
        road_name="N Collins St",
        start_coordinate=[-97.0984, 32.7399],
        end_coordinate=[-97.0983, 32.7485]
    )

    # Candidate incorrectly hallucinating a right turn
    valid, reason = NavigationSafetyValidator.validate("Turn right onto Collins St in 400 feet.", step)
    assert valid is False
    assert "Direction mismatch" in reason

def test_safety_validator_rejects_mismatched_road_name():
    step = RouteStep(
        step_index=0,
        instruction="Turn left onto N Collins St",
        distance_ft=400,
        distance_meters=121.9,
        maneuver=ManeuverType.TURN_LEFT,
        bearing=0.0,
        road_name="N Collins St",
        start_coordinate=[-97.0984, 32.7399],
        end_coordinate=[-97.0983, 32.7485]
    )

    # Hallucinated wrong street name
    valid, reason = NavigationSafetyValidator.validate("Turn left onto Cooper St in 400 feet.", step)
    assert valid is False
    assert "Road name" in reason
