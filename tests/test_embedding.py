import json
from pathlib import Path

from fastapi.testclient import TestClient

from src.main import app
from src.config import CHUNKS_JSON, CHUNKS_WITH_EMBEDDINGS_JSON


client = TestClient(app)


def test_embedding():
    chunk_response = client.post(
        "/documents/chunk",
        json={
            "file_path": "C:\\1RAG\\data\\uploads\\test.txt",
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "admin"
        }
    )

    assert chunk_response.status_code == 200

    response = client.post(
        "/documents/embed",
        json={
            "chunks_path": str(CHUNKS_JSON)
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["chunks_embedded"] > 0
    assert data["embedding_size"] == 384
    assert data["status"] == "embedded"

    assert Path(CHUNKS_WITH_EMBEDDINGS_JSON).is_file()

    with open(CHUNKS_WITH_EMBEDDINGS_JSON, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    assert len(chunks) > 0

    for chunk in chunks:
        assert "embedding" in chunk
        assert len(chunk["embedding"]) == 384
