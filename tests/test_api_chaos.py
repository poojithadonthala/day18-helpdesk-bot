

from fastapi.testclient import TestClient

import app.main as main
from app.auth import API_AUTH_TOKEN


class SimulatedProviderError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(f"Simulated provider error {code}")


def test_provider_500_returns_safe_503(monkeypatch):
    def simulate_provider_failure(*args, **kwargs):
        raise SimulatedProviderError(500)

    monkeypatch.setattr(
        main,
        "generate_answer",
        simulate_provider_failure,
    )

    client = TestClient(main.app)

    response = client.post(
        "/ask",
        json={
            "question": "What is the leave policy?"
        },
        headers={
            "Authorization": f"Bearer {API_AUTH_TOKEN}"
        },
    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "AI service temporarily unavailable. "
        "Please try again later."
    )

    assert "Simulated provider error" not in response.text
