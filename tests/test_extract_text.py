from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_extract_txt(test_document):
    response = client.post(
        "/documents/extract-text",
        json={
            "file_path": str(test_document)
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["text_length"] > 0
    assert "Machine learning" in data["file_text"]


def test_extract_file_not_found(tmp_path):
    response = client.post(
        "/documents/extract-text",
        json={
            "file_path": str(tmp_path / "not_exists.txt")
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"
