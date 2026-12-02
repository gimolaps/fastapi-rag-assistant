from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_rag_not_found(indexed_collection):
    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "private",
            "top_k": 3,
            "collection_name": indexed_collection
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "not_found"
    assert data["confidence"] == "low"
    assert data["used_chunks"] == 0
    assert data["sources"] == []
    assert data["used_problem_type"] is None
