# API Examples

Swagger:

```text
http://127.0.0.1:8000/docs
```

All responses below are illustrative. File paths, chunk counts, scores and generated answers may vary.

Request constraints:

- `access_level`: `public` or `private`.
- `top_k`: integer from 1 to 20 (default: 3).
- `document_type`: `vacancy`, `cv`, `github_project`, `technical_doc` or `support_case`.
- `collection_name`: defaults to the configured collection when omitted. Use an existing collection for search; ingestion can create one.
- `problem_type`: a category supplied during ingestion. Existing categories can be retrieved through the API.

Access levels are metadata filters, not authenticated permissions.

## 1. Upload Document

```http
POST /documents/upload
Content-Type: multipart/form-data
```

Send the document in the form field `file` (.txt, .md or .pdf).

Example response:

```json
{
  "file_name": "machine_learning_rag_test.pdf",
  "file_path": "data/uploads/machine_learning_rag_test.pdf",
  "status": "uploaded"
}
```

Use the returned `file_path` in the ingestion request.

## 2. Ingest Document

```http
POST /documents/ingest
Content-Type: application/json
```

```json
{
  "file_path": "data/uploads/machine_learning_rag_test.pdf",
  "document_type": "technical_doc",
  "problem_type": "machine_learning",
  "access_level": "public",
  "collection_name": "machine_learning"
}
```

Example response:

```json
{
  "filename": "machine_learning_rag_test.pdf",
  "document_type": "technical_doc",
  "problem_type": "machine_learning",
  "access_level": "public",
  "chunks_created": 12,
  "chunks_indexed": 12,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "embedding_size": 384,
  "collection_name": "machine_learning",
  "status": "ingested"
}
```

This performs:

```text
extraction → chunking → embeddings → Chroma indexing
```

## 3. List Collections

```http
GET /documents/collections
```

Example response:

```json
{
  "collections": ["api_troubleshooting", "machine_learning"]
}
```

## 4. List Problem Types

```http
GET /documents/problem-types?collection_name=machine_learning
```

Example response:

```json
{
  "collection_name": "machine_learning",
  "problem_types": ["deep_learning", "machine_learning"]
}
```

Both endpoints read current data from ChromaDB. The Ask RAG page uses them to populate its dropdowns.

## 5. Search Chunks

```http
POST /chat/search
Content-Type: application/json
```

```json
{
  "question": "What is machine learning?",
  "problem_type": "machine_learning",
  "access_level": "public",
  "top_k": 3,
  "collection_name": "machine_learning"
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
      "access_level": "public"
    }
  ],
  "confidence": "medium",
  "status": "searched"
}
```

## 6. Ask a RAG Question

```http
POST /chat/ask-rag
Content-Type: application/json
```

```json
{
  "question": "What is machine learning?",
  "problem_type": "machine_learning",
  "access_level": "public",
  "top_k": 3,
  "collection_name": "machine_learning"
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
  "used_chunks": 1,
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

## 7. Fallback Answer

Request:

```json
{
  "question": "What is machine learning?",
  "problem_type": "wrong_category",
  "access_level": "public",
  "top_k": 3,
  "collection_name": "machine_learning"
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
  "used_chunks": 1,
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

Fallback preserves the original `collection_name` and exact `access_level`; it removes only the problem-type restriction.

## 8. Not Found

If strict and fallback retrieval are both low confidence, the LLM is not called.

Request to `POST /chat/ask-rag`:

```json
{
  "question": "How do I cook a chocolate cake?",
  "problem_type": "machine_learning",
  "access_level": "public",
  "top_k": 3,
  "collection_name": "machine_learning"
}
```

Example response:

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

## 9. Individual Processing Endpoints

These endpoints expose the separate stages that `/documents/ingest` coordinates. All requests use JSON.

| Endpoint | Example request body |
| --- | --- |
| `POST /documents/extract-text` | `{"file_path": "data/uploads/machine_learning_rag_test.pdf"}` |
| `POST /documents/chunk` | `{"file_path": "data/uploads/machine_learning_rag_test.pdf", "document_type": "technical_doc", "problem_type": "machine_learning", "access_level": "public"}` |
| `POST /documents/embed` | `{"chunks_path": "data/processed/chunks.json"}` |
| `POST /documents/index` | `{"embeddings_path": "data/processed/chunks_with_embeddings.json", "collection_name": "machine_learning"}` |

Use the actual configured output paths for processing files.

## 10. Validation and Health

| Request / error | HTTP status |
| --- | --- |
| `GET /health` | 200 |
| Unsupported or empty upload | 400 |
| Unsupported document type during chunking / ingestion | 400 |
| Missing document during extraction | 404 |
| Invalid access level, out-of-range Top K or missing required JSON field | 422 |
| Missing LLM API key or external LLM API failure | 500 |

Example validation error for `top_k: 21` (other fields are valid):

```json
{
  "detail": [
    {
      "type": "less_than_equal",
      "loc": ["body", "top_k"],
      "msg": "Input should be less than or equal to 20",
      "input": 21,
      "ctx": {"le": 20}
    }
  ]
}
```

`GET /health/config` exposes configuration without the LLM API key.

## Recommended Portfolio Demo

```text
1. POST /documents/upload
2. POST /documents/ingest
3. GET /documents/collections and /documents/problem-types
4. POST /chat/search
5. POST /chat/ask-rag
6. Use a wrong problem_type to demonstrate fallback
7. Use an unrelated question to demonstrate not_found
```
