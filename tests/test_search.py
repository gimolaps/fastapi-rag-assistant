from fastapi.testclient import TestClient

from src.main import app


client = TestClient(app)


def test_search(indexed_collection):
    response = client.post(
        "/chat/search",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": indexed_collection
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "searched"
    assert 0 < len(data["results"]) <= 3

    for result in data["results"]:
        assert result["problem_type"] == "machine_learning"
        assert result["access_level"] == "public"


def test_search_wrong_problem_type(indexed_collection):
    response = client.post(
        "/chat/search",
        json={
            "question": "What is machine learning?",
            "problem_type": "docker",
            "access_level": "public",
            "top_k": 3,
            "collection_name": indexed_collection
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["confidence"] == "low"
    assert data["status"] == "not_found"
    assert data["results"] == []


def test_search_wrong_access_level(indexed_collection):
    response = client.post(
        "/chat/search",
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

    assert data["confidence"] == "low"
    assert data["status"] == "not_found"
    assert data["results"] == []
