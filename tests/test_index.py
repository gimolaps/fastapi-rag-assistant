import json

from fastapi.testclient import TestClient

from src.main import app
from src.services.vector_store_service import get_chroma_client


client = TestClient(app)


def test_index_chunks(isolated_storage):
    embeddings_path = isolated_storage[
        "CHUNKS_WITH_EMBEDDINGS_JSON"
    ]

    chunks = [
        {
            "chunk_id": "test_chunk_0",
            "text": "Machine learning test document.",
            "embedding": [0.1] * 384,
            "source_file": "test.txt",
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "public",
            "chunk_index": 0
        }
    ]

    embeddings_path.write_text(
        json.dumps(chunks),
        encoding="utf-8"
    )

    response = client.post(
        "/documents/index",
        json={
            "embeddings_path": str(embeddings_path),
            "collection_name": "test_index_collection"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "indexed"
    assert data["indexed_chunks"] == 1
    assert data["collection_name"] == "test_index_collection"

    collection = get_chroma_client().get_collection(
        name="test_index_collection"
    )

    assert collection.count() == 1

    results = collection.get(
        include=["documents", "metadatas", "embeddings"]
    )

    assert results["ids"][0] == "test_chunk_0"
    assert results["documents"][0] == chunks[0]["text"]

    metadata = results["metadatas"][0]

    assert metadata["problem_type"] == "machine_learning"
    assert metadata["document_type"] == "technical_doc"
    assert metadata["access_level"] == "public"

    assert len(results["embeddings"][0]) == 384
