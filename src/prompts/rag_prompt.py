def build_rag_prompt(question: str, context_chunks: list) -> str:
    model_role = "You are a technical RAG assistant."

    rule = """
Answer the user's question using ONLY the context below.
Do not use external knowledge.
Do not invent information.
"""

    return_context = """
Return only a valid JSON object with the following fields:

- answerable: boolean
- answer: string

Set answerable to true only if the provided context
contains sufficient information to answer the question.

If the context does not contain sufficient information,
set answerable to false and explain that the information
is unavailable in the provided documents.

Do not use external knowledge.
Do not invent information.
Do not wrap the JSON in Markdown code blocks.
"""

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
"""
        )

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
