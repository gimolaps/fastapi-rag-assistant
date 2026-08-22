# AI Job Fit RAG Assistant

FastAPI-based Retrieval-Augmented Generation (RAG) backend for document ingestion, semantic search, and source-grounded LLM answers.

The project accepts documents, extracts and chunks text, creates local embeddings with `sentence-transformers`, stores vectors and metadata in ChromaDB, retrieves relevant chunks with metadata filters, and generates an LLM answer from retrieved context.

## Why this project exists

Many LLM applications need to answer questions from private or domain-specific documents without retraining the model. This project demonstrates an end-to-end RAG backend with document processing, embeddings, vector search, access-aware retrieval, fallback search, LLM integration, testing, and configuration management.

## Main Features

- Document upload
- Text extraction from `.txt`, `.md`, and `.pdf`
- Configurable chunking with overlap
- Metadata enrichment for each chunk
- Local embeddings with `sentence-transformers`
- ChromaDB persistent vector storage
- Semantic vector search
- Strict retrieval by `problem_type` and `access_level`
- Fallback search across categories while preserving `access_level`
- Confidence-based retrieval
- RAG prompt construction
- LLM answer generation
- Source metadata in RAG responses
- Unified document ingestion endpoint
- Pytest API tests
- `.env`-based configuration

## Tech Stack

- Python 3.11
- FastAPI
- Pydantic
- Uvicorn
- PyMuPDF
- sentence-transformers
- `sentence-transformers/all-MiniLM-L6-v2`
- NumPy
- ChromaDB
- LLM API
- python-dotenv
- pytest
- httpx

## Architecture Overview

```text
Document
→ text extraction
→ chunking + metadata
→ embeddings
→ ChromaDB indexing
→ user question
→ query embedding
→ semantic search
→ context building
→ LLM answer
→ answer + sources
```

The LLM does **not** permanently learn uploaded documents. Documents are retrieved dynamically from ChromaDB for each question.

## Retrieval Logic

Strict search:

```text
selected problem_type + selected access_level
```

If strict retrieval has low confidence, fallback search retries across all `problem_type` values while keeping the same `access_level`.

```text
strict success
→ answered

strict low + fallback success
→ answered_with_fallback

strict low + fallback low
→ not_found
```

If retrieval remains `low`, the LLM is not called.

## API Endpoints

| Method | Endpoint | Purpose | Main request | Returns |
|---|---|---|---|---|
| GET | `/health` | Basic health check | — | `status` |
| GET | `/health/config` | Safe runtime config | — | Models, paths, chunk settings, thresholds |
| POST | `/documents/upload` | Upload supported file | Multipart file | Saved file information |
| POST | `/documents/extract-text` | Extract text | `file_path` | Text extraction result |
| POST | `/documents/chunk` | Create chunks + metadata | File path + metadata | Chunk count and preview |
| POST | `/documents/embed` | Create chunk embeddings | `chunks_path` | Model, size, output path |
| POST | `/documents/index` | Index chunks into Chroma | `embeddings_path`, `collection_name` | Indexing report |
| POST | `/documents/ingest` | Full ingestion pipeline | File path + metadata + collection | Ingestion report |
| POST | `/chat/ask` | Simple demo chat | `question`, `category` | Answer/category/sources |
| POST | `/chat/search` | Chroma semantic search | Question, filters, `top_k` | Chunks, scores, confidence |
| POST | `/chat/ask-rag` | RAG answer generation | Question, filters, `top_k` | Answer, sources, confidence, status |

Swagger contains the exact runtime schemas.

## Metadata

Each indexed chunk stores metadata such as:

```text
chunk_id
source_file
document_type
problem_type
access_level
chunk_index
```

Metadata is used for category filtering, access-level filtering, fallback retrieval, source attribution, and debugging.

## Project Structure

```text
.
├── src/
│   ├── api/
│   │   ├── routers/
│   │   └── schemas/
│   ├── prompts/
│   ├── services/
│   ├── config.py
│   └── main.py
├── data/
│   ├── uploads/
│   └── processed/
├── vector_db/
│   └── chroma/
├── tests/
├── docs/
│   ├── architecture.md
│   ├── rag_pipeline.md
│   └── api_examples.md
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Configuration

Create `.env` from `.env.example`.

Example:

```env
LLM_API_KEY=your_api_key_here
LLM_MODEL_NAME=your_llm_model_here
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

CHROMA_DB_PATH=vector_db/chroma
DEFAULT_COLLECTION_NAME=rag_documents_cosine

UPLOAD_DIR=data/uploads
PROCESSED_DIR=data/processed

CHUNK_SIZE=1000
CHUNK_OVERLAP=150

HIGH_CONFIDENCE_THRESHOLD=0.70
MEDIUM_CONFIDENCE_THRESHOLD=0.45
```

Never commit the real `.env` file or a real API key.

## How to Run

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

```powershell
Copy-Item .env.example .env
```

Edit `.env` and provide your local values.

### 4. Start FastAPI

```bash
uvicorn src.main:app --reload
```

### 5. Open Swagger

```text
http://127.0.0.1:8000/docs
```

## How to Test

```bash
python -m pytest -v
```

Tests cover health, chat contracts, upload validation, text extraction, chunking, embeddings, metadata, semantic search, `problem_type` filtering, and `access_level` filtering.

The tests validate stable API contracts rather than exact LLM wording.

## Portfolio Skills Demonstrated

- **FastAPI**
- **RAG**
- **LLM integration**
- **embeddings**
- **vector database / ChromaDB**
- **document processing**
- **semantic search**
- **metadata filtering**
- **access-level filtering**
- **fallback retrieval**
- **confidence-based retrieval**
- **Pydantic**
- **pytest**
- **configuration management**
- **REST API design**

## Documentation

- [`docs/architecture.md`](docs/architecture.md)
- [`docs/rag_pipeline.md`](docs/rag_pipeline.md)
- [`docs/api_examples.md`](docs/api_examples.md)
