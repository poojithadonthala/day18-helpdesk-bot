
import pytest

from src.circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerOpenError,
)


def test_circuit_starts_closed():
    breaker = CircuitBreaker()

    assert breaker.state == "closed"


def test_circuit_opens_after_three_failures():
    breaker = CircuitBreaker(failure_threshold=3)

    for _ in range(3):
        breaker.record_failure()

    assert breaker.state == "open"

    with pytest.raises(CircuitBreakerOpenError):
        breaker.before_request()


def test_circuit_closes_after_success():
    breaker = CircuitBreaker(failure_threshold=3)

    for _ in range(3):
        breaker.record_failure()

    breaker.state = "half-open"
    breaker.record_success()

    assert breaker.state == "closed"
    assert breaker.failure_count == 0


def test_failed_recovery_reopens_circuit():
    breaker = CircuitBreaker(
        failure_threshold=3,
        recovery_timeout=0,
    )

    for _ in range(3):
        breaker.record_failure()

    breaker.before_request()

    assert breaker.state == "half-open"

    breaker.record_failure()

    assert breaker.state == "open"
