from fastapi import APIRouter
from typing import List
from app.models.sources import DataSourceInfo
from app.core.registry import source_registry

router = APIRouter()

@router.get("/sources", response_model=List[DataSourceInfo])
def list_data_sources():
    """
    Auditable Live Data Sources Registry:
    Reports health, endpoints, latencies, error counts, and circuit breaker states.
    """
    return source_registry.list_sources()
