from abc import ABC, abstractmethod
from typing import Any
import time
from app.core.registry import source_registry

class BaseProviderAdapter(ABC):
    """
    Abstract base class for all external service adapters.
    Injects automatic circuit breaker protection, latency tracking, and failure monitoring.
    """
    def __init__(self, source_id: str):
        self.source_id = source_id

    @property
    def breaker(self):
        return source_registry.get_breaker(self.source_id)

    async def execute(self, async_func, *args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = await self.breaker.call(async_func, *args, **kwargs)
            latency_ms = int((time.time() - start_time) * 1000)
            source_registry.record_success(self.source_id, latency_ms)
            return result
        except Exception as e:
            source_registry.record_failure(self.source_id)
            raise e
