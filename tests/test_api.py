from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["service"] == "emma-lite"


def test_chat_endpoint():
    response = client.post(
        "/api/chat",
        json={
            "question": "What time does the clinic start?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "What time does the clinic start?"
    assert data["answer"] != ""
    assert "clinic_hours.pdf" in data["sources"]


def test_chat_empty_question():
    response = client.post(
        "/api/chat",
        json={
            "question": ""
        },
    )

    assert response.status_code == 422


def test_metrics_endpoint():
    response = client.get("/api/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "total_requests" in data
    assert "successful_requests" in data
    assert "failed_requests" in data
    assert "average_latency_ms" in data
    assert "endpoints" in data
