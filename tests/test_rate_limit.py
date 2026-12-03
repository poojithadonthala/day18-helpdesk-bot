import pytest
from fastapi import HTTPException

from app.rate_limit import RateLimiter


def test_requests_within_limit_are_allowed():
    limiter = RateLimiter(max_requests=10, window_seconds=60)

    for _ in range(10):
        limiter.check("user-1")


def test_request_above_limit_is_rejected():
    limiter = RateLimiter(max_requests=10, window_seconds=60)

    for _ in range(10):
        limiter.check("user-1")

    with pytest.raises(HTTPException) as exc:
        limiter.check("user-1")

    assert exc.value.status_code == 429


def test_different_clients_have_separate_limits():
    limiter = RateLimiter(max_requests=2, window_seconds=60)

    limiter.check("user-1")
    limiter.check("user-1")

    limiter.check("user-2")

    with pytest.raises(HTTPException):
        limiter.check("user-1")