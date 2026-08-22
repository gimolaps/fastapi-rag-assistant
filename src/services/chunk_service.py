from src.services.text_extraction_service import text_extraction_by_path
from pathlib import Path
from fastapi import HTTPException
from src.config import CHUNK_SIZE, CHUNK_OVERLAP, CHUNKS_JSON
import json


def text_chunking_metadata(
    file_path,
    document_type,
    problem_type,
    access_level
):
    if document_type not in [
        "vacancy",
        "cv",
        "github_project",
        "technical_doc",
        "support_case"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid document type"
        )

    text = text_extraction_by_path(file_path).get("file_text")

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Text was not extracted"
        )

    source_file = Path(file_path).name
    filename = Path(file_path).stem

    start = 0
    step = CHUNK_SIZE - CHUNK_OVERLAP

    chunks = []
    index = 0

    while start < len(text):
        chunk_text = text[start:start + CHUNK_SIZE]

        chunk_id = f"{filename}_{index}"

        chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "source_file": source_file,
            "document_type": document_type,
            "problem_type": problem_type,
            "access_level": access_level,
            "chunk_index": index
        })

        start += step
        index += 1

    with open(CHUNKS_JSON, "w", encoding="utf-8") as f:
        json.dump(
            chunks,
            f,
            ensure_ascii=False,
            indent=2
        )

    return chunks
