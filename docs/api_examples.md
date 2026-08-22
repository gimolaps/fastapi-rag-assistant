# API Examples

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 1. Ingest Document

```http
POST /documents/ingest
Content-Type: application/json
```

```json
{
  "file_path": "data/uploads/machine_learning_rag_test.pdf",
  "document_type": "technical_doc",
  "problem_type": "machine_learning",
  "access_level": "admin",
  "collection_name": "rag_documents_cosine"
}
```

Example response:

```json
{
  "filename": "machine_learning_rag_test.pdf",
  "document_type": "technical_doc",
  "problem_type": "machine_learning",
  "access_level": "admin",
  "chunks_created": 12,
  "chunks_indexed": 12,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "embedding_size": 384,
  "collection_name": "rag_documents_cosine",
  "status": "ingested"
}
```

This performs:

```text
extraction → chunking → embeddings → Chroma indexing
```

## 2. Search Chunks

```http
POST /chat/search
Content-Type: application/json
```

```json
{
  "question": "What is machine learning?",
  "problem_type": "machine_learning",
  "access_level": "admin",
  "top_k": 3
}
```

Example response:

```json
{
  "question": "What is machine learning?",
  "problem_type": "machine_learning",
  "top_k": 3,
  "results": [
    {
      "chunk_id": "machine_learning_rag_test_0",
      "score": 0.66,
      "text_preview": "Machine Learning - RAG Vector Search Test Document...",
      "source_file": "machine_learning_rag_test.pdf",
      "document_type": "technical_doc",
      "problem_type": "machine_learning",
      "access_level": "admin"
    }
  ],
  "confidence": "medium",
  "status": "searched"
}
```

## 3. Ask a RAG Question

```http
POST /chat/ask-rag
Content-Type: application/json
```

```json
{
  "question": "What is machine learning?",
  "problem_type": "machine_learning",
  "access_level": "admin",
  "top_k": 3
}
```

Example response:

```json
{
  "question": "What is machine learning?",
  "answer": "Machine learning is a field of artificial intelligence in which systems learn patterns from data.",
  "confidence": "medium",
  "selected_problem_type": "machine_learning",
  "used_problem_type": "machine_learning",
  "used_chunks": 3,
  "sources": [
    {
      "chunk_id": "machine_learning_rag_test_0",
      "score": 0.66,
      "source_file": "machine_learning_rag_test.pdf",
      "problem_type": "machine_learning"
    }
  ],
  "status": "answered",
  "message": null
}
```

Exact LLM wording may vary. The API contract is the stable part.

## 4. Fallback Answer

Request:

```json
{
  "question": "What is machine learning?",
  "problem_type": "wrong_category",
  "access_level": "admin",
  "top_k": 3
}
```

Example response:

```json
{
  "question": "What is machine learning?",
  "answer": "Machine learning is a field of artificial intelligence...",
  "confidence": "medium",
  "selected_problem_type": "wrong_category",
  "used_problem_type": "machine_learning",
  "used_chunks": 3,
  "sources": [
    {
      "chunk_id": "machine_learning_rag_test_0",
      "score": 0.66,
      "source_file": "machine_learning_rag_test.pdf",
      "problem_type": "machine_learning"
    }
  ],
  "status": "answered_with_fallback",
  "message": "No relevant chunks were found in selected problem_type. Answer was generated from another allowed category."
}
```

Fallback preserves the original `access_level`.

## 5. Not Found

If strict and fallback retrieval are both low confidence, the LLM is not called.

```json
{
  "question": "How do I cook a chocolate cake?",
  "answer": "No relevant information was found in the selected knowledge base.",
  "confidence": "low",
  "selected_problem_type": "machine_learning",
  "used_problem_type": null,
  "used_chunks": 0,
  "sources": [],
  "status": "not_found",
  "message": "No relevant chunks were found in selected problem_type or other allowed categories."
}
```

## Recommended Portfolio Demo

```text
1. POST /documents/ingest
2. POST /chat/search
3. POST /chat/ask-rag
4. Use a wrong problem_type to demonstrate fallback
5. Use an unrelated question to demonstrate not_found
```
