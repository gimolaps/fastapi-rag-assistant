from fastapi import HTTPException

from src.config import (
    HIGH_CONFIDENCE_THRESHOLD,
    MEDIUM_CONFIDENCE_THRESHOLD
)
from src.services.embedding_service import create_embedding
from src.services.vector_store_service import search_chunks


def retrieve_chunks(
    question,
    problem_type,
    access_level,
    top_k,
    collection_name,
    search_mode="strict"
):
    if search_mode not in ["strict", "fallback"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid search mode"
        )

    question_embedding = create_embedding(question)

    results = search_chunks(
        question_embedding,
        collection_name,
        problem_type,
        access_level,
        top_k,
        search_mode
    )

    if not results:
        return {
            "question": question,
            "problem_type": problem_type,
            "top_k": top_k,
            "results": [],
            "confidence": "low",
            "status": "not_found"
        }

    best_score = float(results[0]["score"])

    if best_score >= HIGH_CONFIDENCE_THRESHOLD:
        confidence = "high"
    elif best_score >= MEDIUM_CONFIDENCE_THRESHOLD:
        confidence = "medium"
    else:
        confidence = "low"

    if confidence == "low":
        return {
            "question": question,
            "problem_type": problem_type,
            "top_k": top_k,
            "results": [],
            "confidence": "low",
            "status": "not_found"
        }

    return {
        "question": question,
        "problem_type": problem_type,
        "top_k": top_k,
        "results": results,
        "confidence": confidence,
        "status": "searched"
    }
