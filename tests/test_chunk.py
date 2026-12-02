from fastapi.testclient import TestClient
from pathlib import Path

from src.main import app
from src.config import CHUNKS_JSON


client = TestClient(app)


def test_chunk_document(test_document, isolated_storage):
    response = client.post(
        "/documents/chunk",
        json={
            "file_path": str(test_document),
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "public"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["chunks_created"] > 0
    assert data["status"] == "chunked"

    assert isolated_storage["CHUNKS_JSON"].is_file()

    assert len(data["preview"]) > 0

    first_chunk = data["preview"][0]

    assert "chunk_id" in first_chunk
    assert "text" in first_chunk
    assert "source_file" in first_chunk
    assert "document_type" in first_chunk
    assert "problem_type" in first_chunk
    assert "access_level" in first_chunk
    assert "chunk_index" in first_chunk


def test_chunk_invalid_document_type(
    test_document,
    isolated_storage
):
    response = client.post(
        "/documents/chunk",
        json={
            "file_path": str(test_document),
            "document_type": "wrong_type",
            "problem_type": "machine_learning",
            "access_level": "public"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid document type"
