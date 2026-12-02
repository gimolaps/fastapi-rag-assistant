from fastapi.testclient import TestClient

from src.main import app
from src.services.vector_store_service import get_chroma_client


client = TestClient(app)


def test_ingest_document(test_document, isolated_storage):
    response = client.post(
        "/documents/ingest",
        json={
            "file_path": str(test_document),
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "public",
            "collection_name": "test_ingest_collection"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ingested"
    assert data["filename"] == "test.txt"
    assert data["document_type"] == "technical_doc"
    assert data["problem_type"] == "machine_learning"
    assert data["access_level"] == "public"

    assert data["chunks_created"] > 0
    assert data["chunks_indexed"] == data["chunks_created"]

    assert data["embedding_size"] == 384
    assert data["collection_name"] == "test_ingest_collection"

    collection = get_chroma_client().get_collection(
        name="test_ingest_collection"
    )

    assert collection.count() == data["chunks_indexed"]
