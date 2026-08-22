# RAG Pipeline

## Core Idea

Retrieval-Augmented Generation combines semantic retrieval with LLM generation.

The LLM does **not** permanently learn uploaded documents and its model weights are not modified during ingestion.

Documents are retrieved dynamically from the vector database for each question.

## 1. Document Upload

A supported file is uploaded or an existing `file_path` is passed to the ingestion endpoint.

Supported formats include:

```text
.txt
.md
.pdf
```

Invalid or empty files are rejected.

## 2. Text Extraction

The extraction service reads the document and returns its text.

If extraction fails, the pipeline stops.

## 3. Chunking

Text is split into overlapping chunks.

Configuration comes from `.env`:

```env
CHUNK_SIZE=1000
CHUNK_OVERLAP=150
```

Overlap helps preserve context across chunk boundaries.

## 4. Metadata Enrichment

Every chunk contains metadata such as:

```json
{
  "chunk_id": "machine_learning_rag_test_0",
  "source_file": "machine_learning_rag_test.pdf",
  "document_type": "technical_doc",
  "problem_type": "machine_learning",
  "access_level": "admin",
  "chunk_index": 0
}
```

Metadata drives filtering, access control, fallback behavior, and source attribution.

## 5. Embedding Generation

Each chunk is converted to an embedding using the configured sentence-transformers model.

Current default:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Embedding size:

```text
384
```

## 6. Chroma Indexing

Chroma stores:

```text
chunk id
document text
embedding
metadata
```

ChromaDB is the primary source for retrieval.

## 7. Query Embedding

The user question is converted to an embedding with the same embedding model.

## 8. Strict Vector Search

The first query uses:

```text
problem_type = selected problem_type
access_level = selected access_level
```

Chroma performs nearest-vector search with cosine distance.

The service converts distance into a similarity-style score:

```text
score = 1 - distance
```

## 9. Confidence Evaluation

Thresholds are configurable:

```text
HIGH_CONFIDENCE_THRESHOLD
MEDIUM_CONFIDENCE_THRESHOLD
```

Typical behavior:

```text
high    → strong retrieval
medium  → usable retrieval
low     → insufficient retrieval
```

## 10. Fallback Search

When strict retrieval is low, fallback searches across other categories while preserving the same `access_level`.

```text
strict:
selected problem_type + access_level

fallback:
any problem_type + same access_level
```

Possible statuses:

```text
answered
answered_with_fallback
not_found
```

## 11. Context Building

For medium/high retrieval, the selected chunks are converted into LLM context.

The prompt contains chunk text and source information.

## 12. LLM Answer Generation

The LLM receives only the context chosen by retrieval.

It is instructed to:

```text
answer only from context
not invent facts
say when context is insufficient
```

The LLM does not directly query Chroma and does not bypass metadata filters.

## 13. Source Return

The API returns answer metadata such as:

```json
{
  "chunk_id": "machine_learning_rag_test_0",
  "score": 0.66,
  "source_file": "machine_learning_rag_test.pdf",
  "problem_type": "machine_learning"
}
```

## Low-Confidence Rule

If strict and fallback retrieval both remain low:

```text
LLM generation is skipped
```

The API returns `not_found` with no sources.

## Complete Flow

```text
Document
→ text extraction
→ chunking
→ metadata
→ embeddings
→ ChromaDB
→ question
→ query embedding
→ strict search
→ confidence
→ fallback if needed
→ context
→ prompt
→ LLM
→ answer + sources
```
