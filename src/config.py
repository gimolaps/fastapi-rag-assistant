import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")


def project_path(value: str) -> Path:
    path = Path(value)

    if path.is_absolute():
        return path

    return PROJECT_DIR / path


LLM_API_KEY = os.getenv("LLM_API_KEY")

LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME")

EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "sentence-transformers/all-MiniLM-L6-v2"
)

CHROMA_DB_PATH = project_path(
    os.getenv(
        "CHROMA_DB_PATH",
        "vector_db/chroma"
    )
)

DEFAULT_COLLECTION_NAME = os.getenv(
    "DEFAULT_COLLECTION_NAME",
    "rag_documents_cosine"
)

UPLOAD_DIR = project_path(
    os.getenv(
        "UPLOAD_DIR",
        "data/uploads"
    )
)

PROCESSED_DIR = project_path(
    os.getenv(
        "PROCESSED_DIR",
        "data/processed"
    )
)

CHUNK_SIZE = int(
    os.getenv(
        "CHUNK_SIZE",
        "1000"
    )
)

CHUNK_OVERLAP = int(
    os.getenv(
        "CHUNK_OVERLAP",
        "150"
    )
)

HIGH_CONFIDENCE_THRESHOLD = float(
    os.getenv(
        "HIGH_CONFIDENCE_THRESHOLD",
        "0.70"
    )
)

MEDIUM_CONFIDENCE_THRESHOLD = float(
    os.getenv(
        "MEDIUM_CONFIDENCE_THRESHOLD",
        "0.45"
    )
)


CHUNKS_JSON = PROCESSED_DIR / "chunks.json"

CHUNKS_WITH_EMBEDDINGS_JSON = (
    PROCESSED_DIR / "chunks_with_embeddings.json"
)
