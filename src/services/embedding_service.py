from pathlib import Path
import json

from fastapi import HTTPException
from sentence_transformers import SentenceTransformer

from src.config import (
    CHUNKS_WITH_EMBEDDINGS_JSON,
    EMBEDDING_MODEL_NAME
)


model = SentenceTransformer(EMBEDDING_MODEL_NAME)


def create_embedding(text: str):
    embedding = model.encode(text)
    return embedding


def add_embeddings_to_chunks(chunks_path):
    if not Path(chunks_path).is_file():
        raise HTTPException(
            status_code=404,
            detail="Chunks file not found"
        )

    if Path(chunks_path).stat().st_size == 0:
        raise HTTPException(
            status_code=400,
            detail="No chunks found"
        )

    with open(
        chunks_path,
        "r",
        encoding="utf-8"
    ) as f:
        chunks = json.load(f)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No chunks found"
        )

    for chunk in chunks:
        text = chunk.get("text")

        if text is None or not text.strip():
            raise HTTPException(
                status_code=400,
                detail="Chunk text is missing"
            )

        embedding = create_embedding(text).tolist()
        chunk["embedding"] = embedding

    with open(
        CHUNKS_WITH_EMBEDDINGS_JSON,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            chunks,
            f,
            ensure_ascii=False,
            indent=2
        )
