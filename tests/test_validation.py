import pytest

from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from src.main import app


client = TestClient(app)


@pytest.mark.parametrize(
    "access_level",
    ["admin", "user", "unknown", ""]
)
def test_invalid_access_level(access_level):
    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": access_level,
            "top_k": 3,
            "collection_name": "test_collection"
        }
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "top_k",
    [-1, 0, 21, 100, "abc", 2.5]
)
def test_invalid_top_k(top_k):
    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": top_k,
            "collection_name": "test_collection"
        }
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "missing_field",
    ["question", "problem_type", "access_level"]
)
def test_missing_required_field(missing_field):
    payload = {
        "question": "What is machine learning?",
        "problem_type": "machine_learning",
        "access_level": "public",
        "top_k": 3,
        "collection_name": "test_collection"
    }

    del payload[missing_field]

    response = client.post(
        "/chat/ask-rag",
        json=payload
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field, value",
    [
        ("question", 123),
        ("problem_type", 123),
        ("collection_name", 123),
        ("question", None),
        ("problem_type", None),
        ("access_level", None)
    ]
)
def test_invalid_field_type(field, value):
    payload = {
        "question": "What is machine learning?",
        "problem_type": "machine_learning",
        "access_level": "public",
        "top_k": 3,
        "collection_name": "test_collection"
    }

    payload[field] = value

    response = client.post(
        "/chat/ask-rag",
        json=payload
    )

    assert response.status_code == 422
