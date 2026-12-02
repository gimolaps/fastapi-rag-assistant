from fastapi.testclient import TestClient

from src.main import app
from src.services.vector_store_service import get_or_create_collection


client = TestClient(app)


def test_get_collections(isolated_storage):
    get_or_create_collection("machine_learning")
    get_or_create_collection("api_troubleshooting")

    response = client.get("/documents/collections")

    assert response.status_code == 200

    data = response.json()

    assert set(data["collections"]) == {
        "machine_learning",
        "api_troubleshooting"
    }


def test_collections_updated(isolated_storage):
    get_or_create_collection("machine_learning")

    response = client.get("/documents/collections")

    assert response.status_code == 200
    assert response.json()["collections"] == ["machine_learning"]

    get_or_create_collection("deep_learning")

    response = client.get("/documents/collections")

    assert response.status_code == 200

    assert set(response.json()["collections"]) == {
        "machine_learning",
        "deep_learning"
    }


def test_empty_collections(isolated_storage):
    response = client.get("/documents/collections")

    assert response.status_code == 200
    assert response.json()["collections"] == []
