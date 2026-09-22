import time
import logging
from enum import Enum
from typing import Callable, Any

logger = logging.getLogger(__name__)

class CircuitState(str, Enum):
    CLOSED = "CLOSED"      # Operating normally
    OPEN = "OPEN"          # Tripped, calls fast-fail
    HALF_OPEN = "HALF_OPEN" # Testing single request to evaluate recovery

class CircuitBreakerOpenException(Exception):
    pass

class CircuitBreaker:
    """
    Circuit breaker for external upstream providers.
    Prevents cascading failures when upstream services (e.g. ArcGIS, OSRM, Overpass) degrade.
    """
    def __init__(
        self,
        name: str,
        failure_threshold: int = 4,
        recovery_timeout_sec: float = 30.0
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout_sec = recovery_timeout_sec
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: float = 0.0

    def can_execute(self) -> bool:
        now = time.time()
        if self.state == CircuitState.OPEN:
            if now - self.last_failure_time >= self.recovery_timeout_sec:
                logger.info(f"CircuitBreaker[{self.name}] entering HALF_OPEN probe state.")
                self.state = CircuitState.HALF_OPEN
                return True
            return False
        return True

    def record_success(self):
        if self.state in (CircuitState.HALF_OPEN, CircuitState.OPEN):
            logger.info(f"CircuitBreaker[{self.name}] recovered to CLOSED state.")
        self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(
                f"CircuitBreaker[{self.name}] TRIPPED to OPEN state after {self.failure_count} failures."
            )

    async def call(self, async_func: Callable, *args, **kwargs) -> Any:
        if not self.can_execute():
            raise CircuitBreakerOpenException(
                f"Circuit breaker '{self.name}' is OPEN. Fast-failing upstream call."
            )

        try:
            result = await async_func(*args, **kwargs)
            self.record_success()
            return result
        except Exception as exc:
            self.record_failure()
            raise exc
