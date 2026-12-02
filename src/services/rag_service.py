import json

from fastapi import HTTPException

from src.services.retrieval_service import retrieve_chunks
from src.prompts.rag_prompt import build_rag_prompt
from src.services.llm_service import generate_answer


def parse_rag_answer(raw_answer: str) -> dict:
    try:
        result = json.loads(raw_answer)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=502,
            detail="Invalid LLM response format"
        ) from e

    if (
        not isinstance(result, dict)
        or not isinstance(result.get("answerable"), bool)
        or not isinstance(result.get("answer"), str)
        or not result["answer"].strip()
    ):
        raise HTTPException(
            status_code=502,
            detail="Invalid LLM response structure"
        )

    return result


def rag_answer(
    question,
    problem_type,
    access_level,
    top_k,
    collection_name
):
    fallback_used = False

    retrieval_result = retrieve_chunks(
        question,
        problem_type,
        access_level,
        top_k,
        collection_name,
        search_mode="strict"
    )

    if retrieval_result["confidence"] == "low":
        fallback_used = True

        retrieval_result = retrieve_chunks(
            question,
            problem_type,
            access_level,
            top_k,
            collection_name,
            search_mode="fallback"
        )

    if retrieval_result["confidence"] == "low":
        return {
            "question": question,
            "answer": "No relevant information was found in the selected knowledge base.",
            "confidence": "low",
            "selected_problem_type": problem_type,
            "used_problem_type": None,
            "used_chunks": 0,
            "sources": [],
            "status": "not_found",
            "message": "No relevant chunks were found in selected problem_type or other allowed categories."
        }

    context_chunks = retrieval_result["results"]

    prompt = build_rag_prompt(
        question,
        context_chunks
    )

    raw_answer = generate_answer(prompt)

    llm_result = parse_rag_answer(raw_answer)

    answer = llm_result["answer"]
    answerable = llm_result["answerable"]

    sources = []

    for chunk in context_chunks:
        sources.append({
            "chunk_id": chunk["chunk_id"],
            "score": chunk["score"],
            "source_file": chunk["source_file"],
            "problem_type": chunk["problem_type"]
        })

    used_problem_type = context_chunks[0]["problem_type"]

    if not answerable:
        status = "insufficient_context"
        message = (
            "Retrieved documents do not contain "
            "sufficient information to answer the question."
        )

    elif fallback_used:
        status = "answered_with_fallback"
        message = (
            "No relevant chunks were found in selected "
            "problem_type. Answer was generated from "
            "another allowed category."
        )

    else:
        status = "answered"
        message = None

    return {
        "question": question,
        "answer": answer,
        "confidence": retrieval_result["confidence"],
        "selected_problem_type": problem_type,
        "used_problem_type": used_problem_type,
        "used_chunks": len(context_chunks),
        "sources": sources,
        "status": status,
        "message": message
    }
