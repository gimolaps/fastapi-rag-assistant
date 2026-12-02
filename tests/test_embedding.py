import json

from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_embedding(test_document, isolated_storage):
    chunk_response = client.post(
        "/documents/chunk",
        json={
            "file_path": str(test_document),
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "public"
        }
    )

    assert chunk_response.status_code == 200

    response = client.post(
        "/documents/embed",
        json={
            "chunks_path": str(isolated_storage["CHUNKS_JSON"])
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["chunks_embedded"] > 0
    assert data["embedding_size"] == 384
    assert data["status"] == "embedded"

    output_path = isolated_storage[
        "CHUNKS_WITH_EMBEDDINGS_JSON"
    ]

    assert output_path.is_file()

    with open(output_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    assert len(chunks) == data["chunks_embedded"]

    for chunk in chunks:
        assert "embedding" in chunk
        assert len(chunk["embedding"]) == 384
