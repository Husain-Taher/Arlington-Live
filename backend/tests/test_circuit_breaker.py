import pytest
import asyncio
from app.core.circuit_breaker import CircuitBreaker, CircuitBreakerOpenException, CircuitState

@pytest.mark.asyncio
async def test_circuit_breaker_normal_success():
    cb = CircuitBreaker(name="test_cb", failure_threshold=2, recovery_timeout_sec=0.1)
    
    async def successful_call():
        return "ok"

    res = await cb.call(successful_call)
    assert res == "ok"
    assert cb.state == CircuitState.CLOSED

@pytest.mark.asyncio
async def test_circuit_breaker_tripping_and_recovery():
    cb = CircuitBreaker(name="test_cb_trip", failure_threshold=2, recovery_timeout_sec=0.1)

    async def failing_call():
        raise ValueError("Network timeout")

    # Call 1: fails
    with pytest.raises(ValueError):
        await cb.call(failing_call)
    assert cb.state == CircuitState.CLOSED

    # Call 2: fails -> threshold reached -> OPEN
    with pytest.raises(ValueError):
        await cb.call(failing_call)
    assert cb.state == CircuitState.OPEN

    # Call 3: should fast-fail with CircuitBreakerOpenException
    with pytest.raises(CircuitBreakerOpenException):
        await cb.call(failing_call)

    # Wait for recovery timeout
    await asyncio.sleep(0.12)
    assert cb.can_execute() is True # Transitions to HALF_OPEN

    # Successful call recovers circuit to CLOSED
    async def successful_call():
        return "recovered"

    res = await cb.call(successful_call)
    assert res == "recovered"
    assert cb.state == CircuitState.CLOSED
