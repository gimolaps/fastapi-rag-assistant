import json

import chromadb

from src.config import CHROMA_DB_PATH


def get_chroma_client():
    return chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )


def get_or_create_collection(collection_name: str):
    client = get_chroma_client()

    collection = client.get_or_create_collection(
        name=collection_name,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    return collection


def index_chunks(
    embeddings_path: str,
    collection_name: str
):
    with open(
        embeddings_path,
        "r",
        encoding="utf-8"
    ) as f:
        chunks = json.load(f)

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for chunk in chunks:
        ids.append(chunk["chunk_id"])
        documents.append(chunk["text"])
        embeddings.append(chunk["embedding"])

        metadata = {
            "chunk_id": chunk["chunk_id"],
            "source_file": chunk["source_file"],
            "document_type": chunk["document_type"],
            "problem_type": chunk["problem_type"],
            "access_level": chunk["access_level"],
            "chunk_index": chunk["chunk_index"]
        }

        metadatas.append(metadata)

    collection = get_or_create_collection(collection_name)

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "collection_name": collection_name,
        "indexed_chunks": len(chunks),
        "vector_db_path": str(CHROMA_DB_PATH),
        "status": "indexed"
    }


def search_chunks(
    question_embedding,
    collection_name: str,
    problem_type: str,
    access_level: str,
    top_k: int,
    search_mode: str = "strict"
):
    client = get_chroma_client()

    collection = client.get_collection(
        name=collection_name
    )

    if search_mode == "strict":
        where_filter = {
            "$and": [
                {
                    "problem_type": problem_type
                },
                {
                    "access_level": access_level
                }
            ]
        }

    elif search_mode == "fallback":
        where_filter = {
            "access_level": access_level
        }

    else:
        raise ValueError("Invalid search mode")

    results = collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=top_k,
        where=where_filter,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    formatted_results = []

    if not results["ids"] or not results["ids"][0]:
        return formatted_results

    for i in range(len(results["ids"][0])):
        chunk_id = results["ids"][0][i]
        text = results["documents"][0][i]
        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i]

        score = 1 - distance

        formatted_results.append({
            "chunk_id": chunk_id,
            "score": float(score),
            "text_preview": text[:200],
            "text": text,
            "source_file": metadata["source_file"],
            "document_type": metadata["document_type"],
            "problem_type": metadata["problem_type"],
            "access_level": metadata["access_level"],
            "chunk_index": metadata["chunk_index"]
        })

    return formatted_results
