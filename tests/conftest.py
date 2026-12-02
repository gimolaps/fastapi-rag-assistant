import pytest
import importlib
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def test_document(tmp_path):
    file_path = tmp_path / "test.txt"

    file_path.write_text(
        "Machine learning is a field of artificial "
        "intelligence that learns patterns from data.",
        encoding="utf-8"
    )

    return file_path


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch):
    paths = {
        "CHUNKS_JSON": tmp_path / "chunks.json",
        "CHUNKS_WITH_EMBEDDINGS_JSON":
            tmp_path / "chunks_with_embeddings.json",
        "CHROMA_DB_PATH": tmp_path / "chroma",
        "UPLOAD_DIR": tmp_path / "uploads",
    }

    modules = [
        "src.config",
        "src.api.routers.documents",
        "src.services.chunk_service",
        "src.services.embedding_service",
        "src.services.vector_store_service",
        "src.services.document_ingestion_service",
        "src.services.document_service",
    ]

    paths["UPLOAD_DIR"].mkdir(exist_ok=True)

    for module_name in modules:
        module = importlib.import_module(module_name)

        for name, path in paths.items():
            if hasattr(module, name):
                monkeypatch.setattr(module, name, path)

    return paths


@pytest.fixture
def indexed_collection(test_document, isolated_storage):
    client = TestClient(app)

    collection_name = "test_collection"

    response = client.post(
        "/documents/ingest",
        json={
            "file_path": str(test_document),
            "document_type": "technical_doc",
            "problem_type": "machine_learning",
            "access_level": "public",
            "collection_name": collection_name
        }
    )

    assert response.status_code == 200
    assert response.json()["chunks_indexed"] > 0

    return collection_name
