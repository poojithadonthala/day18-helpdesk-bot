
import time

from google.genai import types

from src.config import (
    client,
    GEMINI_MODEL,
    GEMINI_FALLBACK_MODEL,
)
from src.retrieve_v2 import retrieve as retrieve_vector
from src.retrieve_hybrid import retrieve as retrieve_hybrid
from src.llm_retry import call_with_fallback, is_retryable_llm_error
from src.circuit_breaker import CircuitBreaker


# Shared circuit breaker for Gemini requests
llm_circuit = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=30,
)


def generate_answer(question, retrieval_method="vector", top_k=3):

    # Step 1: Retrieve relevant policy chunks
    retrieval_start = time.perf_counter()

    if retrieval_method == "hybrid":
        results = retrieve_hybrid(question, top_k=top_k)
    else:
        results = retrieve_vector(question, top_k=top_k)

    retrieval_latency = time.perf_counter() - retrieval_start

    if not results:
        return {
            "question": question,
            "answer": "No relevant policy information was retrieved.",
            "sources": [],
            "retrieval_latency": retrieval_latency,
            "generation_latency": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
        }

    # Step 2: Prepare context from retrieved chunks
    context_parts = []

    for result in results:
        context_parts.append(
            f"Source: {result['section_id']}\n"
            f"Content: {result['text']}"
        )

    context = "\n\n".join(context_parts)

    # Step 3: Create a grounded prompt
    prompt = f"""
You are a company HR and IT policy assistant.

Answer the user's question using only the policy context below.

Rules:
1. Do not use outside knowledge.
2. Do not invent or assume policy details.
3. If the context does not contain the answer, clearly say:
   "The provided policy context does not contain this information."
4. Give a clear and concise answer.
5. Mention the relevant section ID in square brackets.

POLICY CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    # Step 4: Generate an answer with retry, fallback, and circuit breaker
    generation_start = time.perf_counter()

    llm_circuit.before_request()

    try:
        response = call_with_fallback(
            client.models.generate_content,
            primary_model=GEMINI_MODEL,
            fallback_model=GEMINI_FALLBACK_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=250,
            ),
        )

    except Exception as exc:
        if is_retryable_llm_error(exc):
            llm_circuit.record_failure()

        raise

    else:
        llm_circuit.record_success()

    generation_latency = time.perf_counter() - generation_start

    answer = response.text or "No answer was generated."

    # Step 5: Capture token usage
    usage = response.usage_metadata

    input_tokens = (
        getattr(usage, "prompt_token_count", 0) or 0
    ) if usage else 0

    output_tokens = (
        getattr(usage, "candidates_token_count", 0) or 0
    ) if usage else 0

    total_tokens = (
        getattr(usage, "total_token_count", 0) or 0
    ) if usage else 0

    return {
        "question": question,
        "answer": answer,
        "sources": [
            {
                "chunk_id": result["id"],
                "section_id": result["section_id"],
            }
            for result in results
        ],
        "retrieval_latency": retrieval_latency,
        "generation_latency": generation_latency,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
    }


if __name__ == "__main__":
    question = "How many unused casual leave days can be carried forward?"

    for method in ["vector", "hybrid"]:
        print("\n" + "=" * 55)
        print(f"RETRIEVAL METHOD: {method.upper()}")
        print("=" * 55)

        result = generate_answer(
            question,
            retrieval_method=method,
            top_k=3,
        )

        print("\nQuestion:")
        print(result["question"])

        print("\nGenerated Answer:")
        print(result["answer"])

        print("\nRetrieved Sources:")
        for source in result["sources"]:
            print(
                f"- {source['chunk_id']} "
                f"({source['section_id']})"
            )

        print("\nPerformance:")
        print(
            f"Retrieval latency: "
            f"{result['retrieval_latency']:.4f}s"
        )
        print(
            f"Generation latency: "
            f"{result['generation_latency']:.4f}s"
        )
        print(f"Input tokens: {result['input_tokens']}")
        print(f"Output tokens: {result['output_tokens']}")
        print(f"Total tokens: {result['total_tokens']}")
