
import time
from threading import Lock


class CircuitBreakerOpenError(Exception):
    """Raised when the circuit breaker prevents a request."""

    pass


class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=30):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.state = "closed"
        self.opened_at = None
        self.probe_in_progress = False
        self.lock = Lock()

    def before_request(self):
        with self.lock:
            if self.state == "open":
                elapsed = time.monotonic() - self.opened_at

                if elapsed < self.recovery_timeout:
                    raise CircuitBreakerOpenError(
                        "Circuit is open. Service temporarily unavailable."
                    )

                self.state = "half-open"

            if self.state == "half-open":
                if self.probe_in_progress:
                    raise CircuitBreakerOpenError(
                        "Recovery check already in progress."
                    )

                self.probe_in_progress = True

    def record_success(self):
        with self.lock:
            self.failure_count = 0
            self.state = "closed"
            self.opened_at = None
            self.probe_in_progress = False

    def record_failure(self):
        with self.lock:
            self.failure_count += 1
            self.probe_in_progress = False

            if (
                self.failure_count >= self.failure_threshold
                or self.state == "half-open"
            ):
                self.state = "open"
                self.opened_at = time.monotonic()
