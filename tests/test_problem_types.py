from fastapi.testclient import TestClient

from src.main import app
from src.services.vector_store_service import get_or_create_collection


client = TestClient(app)


def test_get_problem_types(isolated_storage):
    collection = get_or_create_collection("test_collection")

    collection.add(
        ids=["chunk_1", "chunk_2", "chunk_3"],
        documents=["Document 1", "Document 2", "Document 3"],
        embeddings=[[0.1] * 384] * 3,
        metadatas=[
            {"problem_type": "machine_learning"},
            {"problem_type": "deep_learning"},
            {"problem_type": "machine_learning"}
        ]
    )

    response = client.get(
        "/documents/problem-types",
        params={"collection_name": "test_collection"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["collection_name"] == "test_collection"

    assert sorted(data["problem_types"]) == [
        "deep_learning",
        "machine_learning"
    ]


def test_problem_types_updated(isolated_storage):
    collection = get_or_create_collection("test_collection")

    collection.add(
        ids=["chunk_1"],
        documents=["Document 1"],
        embeddings=[[0.1] * 384],
        metadatas=[
            {"problem_type": "machine_learning"}
        ]
    )

    response = client.get(
        "/documents/problem-types",
        params={"collection_name": "test_collection"}
    )

    assert response.status_code == 200
    assert response.json()["problem_types"] == ["machine_learning"]

    collection.add(
        ids=["chunk_2"],
        documents=["Document 2"],
        embeddings=[[0.1] * 384],
        metadatas=[
            {"problem_type": "deep_learning"}
        ]
    )

    response = client.get(
        "/documents/problem-types",
        params={"collection_name": "test_collection"}
    )

    assert response.status_code == 200

    assert set(response.json()["problem_types"]) == {
        "machine_learning",
        "deep_learning"
    }


def test_empty_problem_types(isolated_storage):
    get_or_create_collection("empty_collection")

    response = client.get(
        "/documents/problem-types",
        params={"collection_name": "empty_collection"}
    )

    assert response.status_code == 200
    assert response.json()["problem_types"] == []
