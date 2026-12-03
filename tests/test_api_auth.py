
from fastapi.testclient import TestClient

from app.auth import API_AUTH_TOKEN
from app.main import app
import app.main as main_module

client = TestClient(app)


def valid_request():
    return {
        "question": "What is the leave policy?",
        "retrieval_method": "hybrid",
        "top_k": 3,
    }


def fake_answer(question, retrieval_method, top_k):
    return {
        "question": question,
        "answer": "Employees can refer to the company leave policy.",
        "sources": [],
        "retrieval_latency": 0.01,
        "generation_latency": 0.02,
        "input_tokens": 10,
        "output_tokens": 15,
        "total_tokens": 25,
    }


def test_missing_token_returns_401():
    response = client.post("/ask", json=valid_request())

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API token."


def test_incorrect_token_returns_401():
    response = client.post(
        "/ask",
        json=valid_request(),
        headers={"Authorization": "Bearer incorrect-token"},
    )

    assert response.status_code == 401


def test_valid_token_is_accepted(monkeypatch):
    if not API_AUTH_TOKEN:
        raise AssertionError("API_AUTH_TOKEN must be configured for this test.")

    monkeypatch.setattr(main_module, "generate_answer", fake_answer)

    response = client.post(
        "/ask",
        json=valid_request(),
        headers={"Authorization": f"Bearer {API_AUTH_TOKEN}"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == (
        "Employees can refer to the company leave policy."
    )
