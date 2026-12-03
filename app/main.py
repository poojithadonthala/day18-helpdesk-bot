
import asyncio
import logging
import time
from typing import Literal

from fastapi import FastAPI, HTTPException, Depends, Request
from pydantic import BaseModel, Field

from src.generate_answer import generate_answer
from src.llm_retry import is_retryable_llm_error
from src.circuit_breaker import CircuitBreakerOpenError

from app.auth import authenticate_api_token
from app.rate_limit import enforce_rate_limit


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("helpdesk_api")


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="AI Helpdesk Bot API",
    description="Policy-grounded AI helpdesk using RAG and Gemini",
    version="1.1.0",
)


# --------------------------------------------------
# Request logging middleware
# --------------------------------------------------

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        duration = time.perf_counter() - start_time

        logger.info(
            "%s %s | status=%s | duration=%.3fs",
            request.method,
            request.url.path,
            response.status_code,
            duration,
        )

        return response

    except Exception:
        duration = time.perf_counter() - start_time

        logger.exception(
            "%s %s | status=500 | duration=%.3fs",
            request.method,
            request.url.path,
            duration,
        )

        raise


# --------------------------------------------------
# Request and response models
# --------------------------------------------------

class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Question about company HR or IT policies",
    )

    retrieval_method: Literal["vector", "hybrid"] = Field(
        default="hybrid",
        description="Choose vector or hybrid retrieval",
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks to retrieve",
    )


class SourceItem(BaseModel):
    chunk_id: str
    section_id: str


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceItem]
    retrieval_latency: float
    generation_latency: float
    input_tokens: int
    output_tokens: int
    total_tokens: int


# --------------------------------------------------
# API endpoints
# --------------------------------------------------

@app.get("/")
async def root():
    return {
        "message": "AI Helpdesk Bot API is running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post(
    "/ask",
    response_model=AskResponse,
    dependencies=[
        Depends(authenticate_api_token),
        Depends(enforce_rate_limit),
    ],
)
async def ask_question(request: AskRequest):
    try:
        result = await asyncio.to_thread(
            generate_answer,
            request.question,
            request.retrieval_method,
            request.top_k,
        )

        return result

    except CircuitBreakerOpenError as exc:
        logger.warning("Request rejected because circuit breaker is open")

        raise HTTPException(
            status_code=503,
            detail=(
                "AI service temporarily unavailable. "
                "Please try again later."
            ),
        ) from exc

    except Exception as exc:
        if is_retryable_llm_error(exc):
            logger.error("Retryable AI provider error occurred")

            raise HTTPException(
                status_code=503,
                detail=(
                    "AI service temporarily unavailable. "
                    "Please try again later."
                ),
            ) from exc

        logger.exception("Unexpected error while generating answer")

        raise HTTPException(
            status_code=500,
            detail=(
                "An unexpected error occurred while "
                "processing your question."
            ),
        ) from exc
