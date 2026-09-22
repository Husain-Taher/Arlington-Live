from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any
from app.models.envelope import LiveDataEnvelope, DataState
from app.core.freshness import freshness_engine
from app.services.providers.arlington_gis import arlington_gis_adapter
from app.services.signals.predictor import SignalPredictor

router = APIRouter()

@router.get("/signals", response_model=List[LiveDataEnvelope[Dict[str, Any]]])
async def list_signals():
    """
    Returns traffic signals synchronized from City of Arlington Transportation GIS.
    Signal timing is explicitly labeled as PREDICTED with confidence and cycle metrics.
    """
    return await arlington_gis_adapter.get_signals()

@router.get("/signals/{signal_id}/advice", response_model=LiveDataEnvelope[Dict[str, Any]])
async def get_signal_arrival_advice(
    signal_id: str,
    distance_meters: float = Query(250.0, ge=1.0),
    speed_mps: float = Query(13.4, ge=1.0) # ~30 mph
):
    signals = await arlington_gis_adapter.get_signals()
    target_sig = next((s for s in signals if s.entity_id == signal_id), None)
    if not target_sig:
        raise HTTPException(status_code=404, detail="Signal not found in Arlington database")
    
    val = target_sig.value
    cycle = val.get("cycle_length_sec", 90)
    name = val.get("intersection_name", "Arlington Intersection")

    advice = SignalPredictor.calculate_arrival_advice(
        signal_id=signal_id,
        intersection_name=name,
        distance_meters=distance_meters,
        speed_mps=speed_mps,
        cycle_length_sec=cycle
    )

    return freshness_engine.wrap(
        entity_id=f"advice-{signal_id}",
        entity_type="signal_advice",
        value={
            "signal_id": signal_id,
            "intersection_name": name,
            "distance_meters": distance_meters,
            "eta_seconds": advice.eta_seconds,
            "predicted_phase": advice.predicted_phase.value,
            "advice_text": advice.advice_text
        },
        source_provider="signal_prediction_model",
        source_id=signal_id,
        confidence=advice.confidence,
        target_state=DataState.PREDICTED,
        custom_ttl_sec=15
    )
