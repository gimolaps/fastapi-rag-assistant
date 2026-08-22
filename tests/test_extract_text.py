from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_extract_txt():
    response = client.post(
        "/documents/extract-text",
        json={
            "file_path": "C:\\1RAG\\data\\uploads\\test.txt"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "text_length" in data
    assert data["text_length"] > 0


def test_extract_file_not_found():
    response = client.post(
        "/documents/extract-text",
        json={
            "file_path": "C:\\1RAG\\data\\uploads\\not_exists.txt"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"
