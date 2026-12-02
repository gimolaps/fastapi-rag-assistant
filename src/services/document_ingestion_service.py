from src.services.vector_store_service import index_chunks
from src.services.embedding_service import add_embeddings_to_chunks
from src.services.chunk_service import text_chunking_metadata
from src.config import (
    EMBEDDING_MODEL_NAME,
    CHUNKS_JSON,
    CHUNKS_WITH_EMBEDDINGS_JSON
)
import json
from pathlib import Path
from typing import Literal
AccessLevel = Literal["public", "private"]


def ingest_document(
    file_path: str,
    document_type: str,
    problem_type: str,
    access_level: AccessLevel,
    collection_name: str
):
    text_chunking_metadata(
        file_path,
        document_type,
        problem_type,
        access_level
    )

    with open(
        CHUNKS_JSON,
        "r",
        encoding="utf-8"
    ) as f:
        chunks = json.load(f)

    add_embeddings_to_chunks(
        CHUNKS_JSON
    )

    index_result = index_chunks(
        CHUNKS_WITH_EMBEDDINGS_JSON,
        collection_name
    )

    return {
        "filename": Path(file_path).name,
        "document_type": document_type,
        "problem_type": problem_type,
        "access_level": access_level,
        "chunks_created": len(chunks),
        "chunks_indexed": index_result["indexed_chunks"],
        "embedding_model": EMBEDDING_MODEL_NAME,
        "embedding_size": 384,
        "collection_name": collection_name,
        "status": "ingested"
    }
