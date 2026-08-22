import numpy as np


def cosine_similarity(vector_a, vector_b):
    similarity = np.dot(vector_a, vector_b) / \
        (np.linalg.norm(vector_a)*np.linalg.norm(vector_b))
    return similarity


def search_similar_chunks(question_embedding, chunks, top_k):
    new_chunk_list = []
    for chunk in chunks:
        embedding = chunk["embedding"]
        score = cosine_similarity(question_embedding, embedding)
        chunk["score"] = score
        new_chunk_list.append(chunk)
    new_chunk_list.sort(key=lambda chunk: chunk["score"], reverse=True)
    return new_chunk_list[:top_k]
