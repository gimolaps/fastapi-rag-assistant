from fastapi import APIRouter

from src.config import (
    EMBEDDING_MODEL_NAME,
    LLM_MODEL_NAME,
    CHROMA_DB_PATH,
    DEFAULT_COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    HIGH_CONFIDENCE_THRESHOLD,
    MEDIUM_CONFIDENCE_THRESHOLD
)


router = APIRouter(
    prefix="/health",
    tags=["health"]
)


@router.get("")
def health():
    return {
        "status": "ok"
    }


@router.get("/config")
def health_config():
    return {
        "embedding_model_name": EMBEDDING_MODEL_NAME,
        "llm_model_name": LLM_MODEL_NAME,
        "chroma_db_path": str(CHROMA_DB_PATH),
        "default_collection_name": DEFAULT_COLLECTION_NAME,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "thresholds": {
            "high": HIGH_CONFIDENCE_THRESHOLD,
            "medium": MEDIUM_CONFIDENCE_THRESHOLD
        }
    }
