from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_upload_txt():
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


def test_upload_invalid_file_type():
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


def test_upload_empty_file():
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
