from fastapi.testclient import TestClient

from src.main import app


client = TestClient(app)


def test_chat_ask():
    response = client.post(
        "/chat/ask",
        json={
            "question": "What is machine learning?",
            "category": "machine_learning"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "answer" in data
    assert "category" in data
    assert "sources" in data

    assert data["category"] == "machine_learning"
