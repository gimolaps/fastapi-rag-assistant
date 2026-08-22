# Architecture

## Overview

The project is organized as a layered FastAPI backend:

```text
Client
→ FastAPI routers
→ Pydantic schemas
→ Services
→ Embedding model / ChromaDB / LLM API
```

The main architectural goal is to keep API transport, business logic, retrieval logic, and infrastructure concerns separated.

## `src/api/routers`

Contains HTTP endpoints such as:

```text
health.py
documents.py
chat.py
```

Routers should mainly accept requests, validate them through schemas, call services, and return responses.

## `src/api/schemas`

Contains Pydantic request/response models.

Schemas define contracts for upload, extraction, chunking, embeddings, indexing, ingestion, search, and RAG responses.

## `src/services`

Contains business logic.

### `document_service.py`

Handles upload validation and local file saving.

### `text_extraction_service.py`

Extracts text from supported file formats.

### `chunk_service.py`

Splits text into overlapping chunks and attaches metadata.

### `embedding_service.py`

Loads the configured sentence-transformers model and creates embeddings.

### `vector_store_service.py`

Owns ChromaDB integration:

- persistent Chroma client;
- collection creation;
- chunk indexing;
- embeddings and metadata storage;
- strict and fallback vector queries;
- conversion of cosine distance to application score.

### `retrieval_service.py`

Creates the query embedding, calls vector search, and calculates retrieval confidence.

### `rag_service.py`

Coordinates the RAG flow:

```text
strict retrieval
→ fallback if needed
→ context
→ prompt
→ LLM
→ answer + sources
```

### `llm_service.py`

Isolates the external LLM API call.

### `document_ingestion_service.py`

Coordinates:

```text
document
→ extraction
→ chunking
→ embeddings
→ Chroma indexing
```

## `src/prompts`

Contains RAG prompt construction.

The prompt includes the assistant role, grounding rules, retrieved chunk context, source metadata, and the user question.

## `src/config.py`

Central configuration layer.

```text
.env
→ config.py
→ services
```

Examples of managed settings:

```text
EMBEDDING_MODEL_NAME
LLM_MODEL_NAME
CHROMA_DB_PATH
DEFAULT_COLLECTION_NAME
CHUNK_SIZE
CHUNK_OVERLAP
HIGH_CONFIDENCE_THRESHOLD
MEDIUM_CONFIDENCE_THRESHOLD
```

## `data`

```text
data/
├── uploads/
└── processed/
```

`uploads/` contains uploaded files.

`processed/` contains debug/intermediate files such as `chunks.json` and `chunks_with_embeddings.json`.

JSON is useful for inspection, but ChromaDB is the primary retrieval source.

## `vector_db`

Persistent Chroma storage:

```text
vector_db/chroma/
```

## `tests`

Pytest tests for the main API contracts and processing stages.

## `docs`

Project documentation:

```text
architecture.md
rag_pipeline.md
api_examples.md
```

## Dependency Flow

```text
POST /chat/ask-rag
→ rag_service
→ retrieval_service
→ vector_store_service
→ ChromaDB
```

Then:

```text
rag_service
→ rag_prompt
→ llm_service
→ LLM API
```

## Access-Level Boundary

Strict search filters by:

```text
problem_type + access_level
```

Fallback removes only the category restriction:

```text
any problem_type + same access_level
```

Fallback therefore does not expand permissions.

## Secrets

`LLM_API_KEY` is read through configuration but is never returned by `GET /health/config`.
