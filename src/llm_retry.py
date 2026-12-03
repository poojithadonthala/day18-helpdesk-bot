
import httpx
import logging

from tenacity import (
    Retrying,
    retry_if_exception,
    stop_after_attempt,
    wait_random_exponential,
)

logger = logging.getLogger(__name__)


def is_retryable_llm_error(exc):
    """Identify temporary LLM provider failures."""
    if isinstance(exc, (TimeoutError, httpx.TimeoutException)):
        return True

    status_code = getattr(exc, "code", None)

    if status_code is None:
        status_code = getattr(exc, "status_code", None)

    try:
        status_code = int(status_code)
    except (TypeError, ValueError):
        return False

    return status_code == 429 or 500 <= status_code < 600


def log_retry(retry_state):
    error = retry_state.outcome.exception()

    logger.warning(
        "LLM request failed: %s. Retry attempt %s/%s in %.2f seconds.",
        error,
        retry_state.attempt_number,
        retry_state.retry_object.stop.max_attempt_number,
        retry_state.next_action.sleep,
    )


def call_with_retry(
    operation,
    *args,
    max_attempts=4,
    wait_strategy=None,
    **kwargs,
):
    """Execute an LLM operation with bounded retries and jitter."""
    retrying = Retrying(
        retry=retry_if_exception(is_retryable_llm_error),
        wait=(
            wait_strategy
            if wait_strategy is not None
            else wait_random_exponential(multiplier=1, max=8)
        ),
        stop=stop_after_attempt(max_attempts),
        before_sleep=log_retry,
        reraise=True,
    )

    return retrying(operation, *args, **kwargs)


def call_with_fallback(
    operation,
    primary_model,
    fallback_model=None,
    *args,
    **kwargs,
):
    """Try the primary model, then an optional fallback model."""

    try:
        logger.info("Attempting primary model: %s", primary_model)

        return call_with_retry(
            operation,
            *args,
            model=primary_model,
            **kwargs,
        )

    except Exception as exc:
        if not is_retryable_llm_error(exc):
            raise

        if not fallback_model or fallback_model == primary_model:
            raise

        logger.warning(
            "Primary model %s unavailable. Switching to fallback model %s.",
            primary_model,
            fallback_model,
        )

        return call_with_retry(
            operation,
            *args,
            model=fallback_model,
            **kwargs,
        )
