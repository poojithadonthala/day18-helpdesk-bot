import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request


class RateLimiter:
    def __init__(self, max_requests=10, window_seconds=60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = Lock()

    def check(self, client_id):
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self.lock:
            history = self.requests[client_id]

            while history and history[0] <= cutoff:
                history.popleft()

            if len(history) >= self.max_requests:
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded. Try again later.",
                )

            history.append(now)


rate_limiter = RateLimiter(
    max_requests=10,
    window_seconds=60,
)


async def enforce_rate_limit(request: Request):
    client_id = (
        request.client.host
        if request.client
        else "unknown"
    )

    rate_limiter.check(client_id)