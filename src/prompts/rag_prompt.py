

def build_rag_prompt(question: str, context_chunks: list) -> str:
    model_role = "You are a technical RAG assistant."
    rule = "Answer the user's question using ONLY the context below. If the context does not contain enough information, say that the answer was not found in the provided documents. Do not invent facts."
    return_context = "Return a clear answer and mention which sources were used."
    context_parts = []
    for context_chunk in context_chunks:
        chunk_id = context_chunk.get("chunk_id")
        source_file = context_chunk.get("source_file")
        score = context_chunk.get("score")
        text = context_chunk.get("text")

        context_parts.append(
            f"""
Source:
chunk_id: {chunk_id}
source_file: {source_file}
score: {score}

Text:
{text}
""")
    context_text = "\n\n---\n\n".join(context_parts)

    prompt = f"""
Model role: 
{model_role}
Rules: 
{rule}
Context text:
{context_text}
Question:
{question}
Return:
{return_context}
"""
    return prompt
