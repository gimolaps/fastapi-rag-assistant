from fastapi.testclient import TestClient

from src.main import app


client = TestClient(app)


def test_search():
    response = client.post(
        "/chat/search",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "admin",
            "top_k": 3,
            "collection_name": "rag_documents_cosine"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "searched"
    assert data["confidence"] in ["medium", "high"]
    assert len(data["results"]) <= 3
    assert len(data["results"]) > 0

    for result in data["results"]:
        assert "chunk_id" in result
        assert "score" in result
        assert "source_file" in result
        assert "problem_type" in result
        assert "access_level" in result

        assert result["problem_type"] == "machine_learning"
        assert result["access_level"] == "admin"


def test_search_wrong_problem_type():
    response = client.post(
        "/chat/search",
        json={
            "question": "What is machine learning?",
            "problem_type": "docker",
            "access_level": "admin",
            "top_k": 3,
            "collection_name": "rag_documents_cosine"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["confidence"] == "low"
    assert data["status"] == "not_found"
    assert data["results"] == []


def test_search_wrong_access_level():
    response = client.post(
        "/chat/search",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": "rag_documents_cosine"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["confidence"] == "low"
    assert data["status"] == "not_found"
    assert data["results"] == []
