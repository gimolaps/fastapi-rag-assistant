from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_upload_txt(isolated_storage):
    files = {
        "file": (
            "test.txt",
            b"Hello RAG",
            "text/plain"
        )
    }

    response = client.post(
        "/documents/upload",
        files=files
    )

    assert response.status_code == 200

    data = response.json()

    saved_file = isolated_storage["UPLOAD_DIR"] / "test.txt"

    assert data["status"] == "uploaded"
    assert saved_file.is_file()
    assert saved_file.read_bytes() == b"Hello RAG"
    assert data["file_name"] == "test.txt"
    assert "file_path" in data


def test_upload_invalid_file_type(isolated_storage):
    files = {
        "file": (
            "test.exe",
            b"fake exe content",
            "application/octet-stream"
        )
    }

    response = client.post(
        "/documents/upload",
        files=files
    )

    assert response.status_code == 400


def test_upload_empty_file(isolated_storage):
    files = {
        "file": (
            "empty.txt",
            b"",
            "text/plain"
        )
    }

    response = client.post(
        "/documents/upload",
        files=files
    )

    assert response.status_code == 400
