import pytest
import numpy as np
import json

from unittest.mock import Mock
from fastapi.testclient import TestClient

from src.main import app
from src.services import rag_service
from src.services import retrieval_service
from src.services.vector_store_service import get_or_create_collection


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


@pytest.fixture
def rag_setup(isolated_storage, monkeypatch):
    collection_name = "test_rag_collection"

    collection = get_or_create_collection(collection_name)

    embedding = [1.0] + [0.0] * 383

    collection.add(
        ids=["public_chunk", "private_chunk"],
        documents=[
            "Machine learning learns patterns from data.",
            "Private machine learning information."
        ],
        embeddings=[embedding, embedding],
        metadatas=[
            {
                "chunk_id": "public_chunk",
                "source_file": "public.txt",
                "document_type": "technical_doc",
                "problem_type": "machine_learning",
                "access_level": "public",
                "chunk_index": 0
            },
            {
                "chunk_id": "private_chunk",
                "source_file": "private.txt",
                "document_type": "technical_doc",
                "problem_type": "machine_learning",
                "access_level": "private",
                "chunk_index": 0
            }
        ]
    )

    monkeypatch.setattr(
        retrieval_service,
        "create_embedding",
        lambda text: np.array(embedding)
    )

    mock_llm = Mock(
        return_value=json.dumps({
            "answerable": True,
            "answer": "Machine learning learns patterns from data."
        })
    )

    monkeypatch.setattr(
        rag_service,
        "generate_answer",
        mock_llm
    )

    return collection, collection_name, mock_llm


def test_rag_strict(rag_setup):
    collection, collection_name, mock_llm = rag_setup

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered"
    assert data["confidence"] == "high"
    assert data["selected_problem_type"] == "machine_learning"
    assert data["used_problem_type"] == "machine_learning"
    assert data["used_chunks"] == 1
    assert data["message"] is None

    assert data["sources"][0]["chunk_id"] == "public_chunk"
    assert data["answer"] == json.loads(mock_llm.return_value)["answer"]

    mock_llm.assert_called_once()


def test_rag_fallback(rag_setup):
    collection, collection_name, mock_llm = rag_setup

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "wrong_category",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered_with_fallback"
    assert data["selected_problem_type"] == "wrong_category"
    assert data["used_problem_type"] == "machine_learning"
    assert data["confidence"] == "high"
    assert data["used_chunks"] == 1
    assert data["message"] is not None

    assert data["sources"][0]["chunk_id"] == "public_chunk"

    mock_llm.assert_called_once()


def test_rag_not_found(rag_setup, monkeypatch):
    collection, collection_name, mock_llm = rag_setup

    unrelated_embedding = [-1.0] + [0.0] * 383

    monkeypatch.setattr(
        retrieval_service,
        "create_embedding",
        lambda text: np.array(unrelated_embedding)
    )

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "How to cook a chocolate cake?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "not_found"
    assert data["confidence"] == "low"
    assert data["used_chunks"] == 0
    assert data["used_problem_type"] is None
    assert data["sources"] == []

    mock_llm.assert_not_called()


def test_rag_access_boundary(rag_setup):
    collection, collection_name, mock_llm = rag_setup

    collection.delete(ids=["public_chunk"])

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "wrong_category",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "not_found"
    assert data["confidence"] == "low"
    assert data["sources"] == []
    assert data["used_chunks"] == 0

    mock_llm.assert_not_called()


def test_rag_insufficient_context(rag_setup):
    collection, collection_name, mock_llm = rag_setup

    mock_llm.return_value = json.dumps({
        "answerable": False,
        "answer": "The provided documents do not contain this information."
    })

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "Who invented machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "insufficient_context"
    assert data["confidence"] == "high"
    assert data["used_chunks"] == 1
    assert data["message"] is not None

    assert data["answer"] == (
        "The provided documents do not contain this information."
    )

    assert data["sources"][0]["chunk_id"] == "public_chunk"

    mock_llm.assert_called_once()


def test_rag_invalid_json(rag_setup):
    collection, collection_name, mock_llm = rag_setup

    mock_llm.return_value = "This is not a JSON response."

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 502

    assert response.json()["detail"] == (
        "Invalid LLM response format"
    )

    mock_llm.assert_called_once()


@pytest.mark.parametrize(
    "invalid_response",
    [
        {},
        [],
        None,
        {"answer": "Some answer"},
        {"answerable": True},
        {"answerable": "true", "answer": "Some answer"},
        {"answerable": True, "answer": 123},
        {"answerable": True, "answer": None},
        {"answerable": True, "answer": ""},
        {"answerable": True, "answer": "   "}
    ]
)
def test_rag_invalid_structure(rag_setup, invalid_response):
    collection, collection_name, mock_llm = rag_setup

    mock_llm.return_value = json.dumps(invalid_response)

    response = client.post(
        "/chat/ask-rag",
        json={
            "question": "What is machine learning?",
            "problem_type": "machine_learning",
            "access_level": "public",
            "top_k": 3,
            "collection_name": collection_name
        }
    )

    assert response.status_code == 502

    assert response.json()["detail"] == (
        "Invalid LLM response structure"
    )

    mock_llm.assert_called_once()
