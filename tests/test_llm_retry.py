
import logging

import pytest
from tenacity import wait_none

from src.llm_retry import call_with_retry, call_with_fallback


class SimulatedAPIError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(f"Simulated HTTP {code}")


def test_429_retries_then_succeeds(caplog):
    calls = {"count": 0}

    def operation():
        calls["count"] += 1

        if calls["count"] < 3:
            raise SimulatedAPIError(429)

        return "success"

    with caplog.at_level(logging.WARNING):
        result = call_with_retry(
            operation,
            max_attempts=4,
            wait_strategy=wait_none(),
        )

    assert result == "success"
    assert calls["count"] == 3
    assert "Retry attempt" in caplog.text


def test_503_retries_then_succeeds():
    calls = {"count": 0}

    def operation():
        calls["count"] += 1

        if calls["count"] < 2:
            raise SimulatedAPIError(503)

        return "success"

    result = call_with_retry(
        operation,
        max_attempts=4,
        wait_strategy=wait_none(),
    )

    assert result == "success"
    assert calls["count"] == 2


def test_400_does_not_retry():
    calls = {"count": 0}

    def operation():
        calls["count"] += 1
        raise SimulatedAPIError(400)

    with pytest.raises(SimulatedAPIError):
        call_with_retry(
            operation,
            max_attempts=4,
            wait_strategy=wait_none(),
        )

    assert calls["count"] == 1


def test_retries_stop_after_max_attempts():
    calls = {"count": 0}

    def operation():
        calls["count"] += 1
        raise SimulatedAPIError(503)

    with pytest.raises(SimulatedAPIError):
        call_with_retry(
            operation,
            max_attempts=3,
            wait_strategy=wait_none(),
        )

    assert calls["count"] == 3


def test_httpx_timeout_retries_then_succeeds():
    import httpx

    calls = {"count": 0}

    def operation():
        calls["count"] += 1

        if calls["count"] == 1:
            raise httpx.ReadTimeout("Simulated request timeout")

        return "success"

    result = call_with_retry(
        operation,
        max_attempts=4,
        wait_strategy=wait_none(),
    )

    assert result == "success"
    assert calls["count"] == 2


def test_fallback_is_not_used_when_primary_succeeds():
    calls = []

    def operation(model):
        calls.append(model)
        return f"success from {model}"

    result = call_with_fallback(
        operation,
        primary_model="primary-test-model",
        fallback_model="backup-test-model",
        wait_strategy=wait_none(),
    )

    assert result == "success from primary-test-model"
    assert calls == ["primary-test-model"]


def test_fallback_is_used_after_primary_failure():
    calls = []

    def operation(model):
        calls.append(model)

        if model == "primary-test-model":
            raise SimulatedAPIError(503)

        return "fallback success"

    result = call_with_fallback(
        operation,
        primary_model="primary-test-model",
        fallback_model="backup-test-model",
        max_attempts=2,
        wait_strategy=wait_none(),
    )

    assert result == "fallback success"
    assert calls == [
        "primary-test-model",
        "primary-test-model",
        "backup-test-model",
    ]


def test_fallback_failure_is_propagated():
    calls = []

    def operation(model):
        calls.append(model)
        raise SimulatedAPIError(503)

    with pytest.raises(SimulatedAPIError):
        call_with_fallback(
            operation,
            primary_model="primary-test-model",
            fallback_model="backup-test-model",
            max_attempts=2,
            wait_strategy=wait_none(),
        )

    assert calls == [
        "primary-test-model",
        "primary-test-model",
        "backup-test-model",
        "backup-test-model",
    ]
