# Architecture

## 1. Project structure

RAG Assistant is a web application built with FastAPI. It uploads documents, indexes their contents in ChromaDB, and generates answers using retrieved text and an external LLM.

```text
project/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routers/
│   │   │   ├── health.py
│   │   │   ├── documents.py
│   │   │   └── chat.py
│   │   └── schemas/
│   │       └── schemas.py
│   ├── services/
│   │   ├── document_service.py
│   │   ├── text_extraction_service.py
│   │   ├── chunk_service.py
│   │   ├── embedding_service.py
│   │   ├── vector_store_service.py
│   │   ├── vector_search_service.py
│   │   ├── retrieval_service.py
│   │   ├── rag_service.py
│   │   ├── llm_service.py
│   │   └── document_ingestion_service.py
│   └── prompts/
│       └── rag_prompt.py
├── data/
│   ├── uploads/
│   └── processed/
│       ├── chunks.json
│       └── chunks_with_embeddings.json
├── vector_db/
│   └── chroma/
├── tests/
└── docs/
```

This tree shows the known backend, storage, test and documentation structure. The frontend is described separately because its exact directory paths were not available for verification.

## 2. `src/` — Application code

Contains the application entry point, configuration, API, document processing, retrieval and answer generation.

| File | Responsibility |
| --- | --- |
| `main.py` | FastAPI application entry point (`src.main:app`); the application object used by the server and API tests. |
| `config.py` | Central settings for storage paths, embedding and LLM models, chunk size and overlap, default collection and confidence thresholds. Reads configuration including `LLM_API_KEY`. |

### 2.1. `src/api/` — HTTP interface

Contains routes that receive requests and Pydantic schemas that define the JSON contracts. Routers pass validated data to services and return their results.

#### `src/api/routers/`

| File | Endpoint / page | Responsibility |
| --- | --- | --- |
| `health.py` | `GET /health`, `GET /health/config` | Application status and non-secret configuration; supports diagnostics. |
| `documents.py` | Documents (`/ui/upload`): `POST /documents/upload`, `/documents/ingest` | Receives an uploaded file and ingestion metadata; delegates saving and processing to services. |
| `documents.py` | API Docs (`/docs`): `POST /documents/extract-text`, `/documents/chunk`, `/documents/embed`, `/documents/index` | Exposes individual processing stages for direct API use and debugging. |
| `documents.py` | Ask RAG (`/ui/chat`): `GET /documents/collections`, `/documents/problem-types` | Returns current collection names and unique problem types from a selected collection. |
| `chat.py` | Ask RAG (`/ui/chat`): `POST /chat/ask-rag` | Receives the question and retrieval parameters; calls the RAG service and returns the answer, confidence and sources. |
| `chat.py` | API Docs (`/docs`): `POST /chat/search` | Returns relevant chunks and retrieval confidence without generating an LLM answer. |

#### `src/api/schemas/schemas.py`

Defines and validates request and response models for all main processing stages.

- `ChunkRequest`, `IngestRequest`: document path and metadata.
- `SearchRequest`, `RagAskRequest`: question, category, collection, access level and `top_k`.
- `CollectionsResponse`, `ProblemTypesResponse`: dynamic dropdown data.
- Response models: structured results for uploads, processing, search and RAG answers.

`access_level` accepts `public` or `private`. `top_k` accepts integers from 1 to 20, with a default of 3 in search and RAG requests. Invalid schema values are rejected with HTTP 422.

### 2.2. `src/services/` — Processing and business logic

Contains the functions called by API routers and other services. Each file handles a separate stage of the system.

| File | Main functions | Responsibility / feature |
| --- | --- | --- |
| `document_service.py` | `document_service_file_upload()` | Documents: accepts `.txt`, `.md` and `.pdf`, rejects unsupported or empty files and saves the original file. |
| `text_extraction_service.py` | `text_extraction_by_path()` | Documents: reads TXT/MD as UTF-8 and extracts PDF text with `pypdf`; returns text and file information. |
| `chunk_service.py` | `text_chunking_metadata()` | Documents: validates `document_type`, splits extracted text into overlapping chunks, attaches metadata and writes `chunks.json`. |
| `embedding_service.py` | `create_embedding()`, `add_embeddings_to_chunks()` | Documents and Ask RAG: loads the configured SentenceTransformer model, creates document/query embeddings and writes `chunks_with_embeddings.json`. |
| `vector_store_service.py` | `get_chroma_client()`, `get_or_create_collection()`, `index_chunks()`, `search_chunks()`, `get_collections()`, `get_problem_types()` | Documents and Ask RAG: manages persistent ChromaDB collections, stores chunks and metadata, executes filtered vector searches, calculates scores and supplies dropdown values. |
| `vector_search_service.py` | `cosine_similarity()`, `search_similar_chunks()` | Standalone NumPy similarity search over in-memory chunks. The current RAG retrieval flow uses ChromaDB through `vector_store_service.py` instead. |
| `retrieval_service.py` | `retrieve_chunks()` | Ask RAG and Search API: embeds questions, performs vector retrieval and evaluates confidence using the best result's score. Returns no results if confidence is low. |
| `rag_service.py` | `rag_answer()` | Ask RAG: coordinates strict and fallback retrieval, prompt creation, answer generation and source attribution. Skips the LLM if both searches have low confidence. |
| `llm_service.py` | `generate_answer()` | Ask RAG: sends the prompt to the configured OpenAI model using the Responses API and returns generated text; handles missing keys and API failures. |
| `document_ingestion_service.py` | `ingest_document()` | Documents: coordinates extraction (through chunking), chunking, embeddings and Chroma indexing; returns ingestion statistics. |

`chunk_service.py` accepts five document types: `vacancy`, `cv`, `github_project`, `technical_doc`, `support_case`. Problem types are supplied during ingestion and stored as metadata. Collections are created as needed during indexing.

### 2.3. `src/prompts/` — Prompt construction

| File | Responsibility |
| --- | --- |
| `rag_prompt.py` | `build_rag_prompt()` combines the question, retrieved text, source metadata and grounding instructions into the prompt passed to the LLM. Used by Ask RAG. |

## 3. Frontend — Web interface

The frontend uses HTML templates, CSS and JavaScript. It communicates with FastAPI through HTTP requests.

### Pages

| Page | URL | Responsibility |
| --- | --- | --- |
| Overview | `/` | Application landing page and navigation. |
| Documents / Upload & Ingest | `/ui/upload` | Upload a document, enter its metadata and collection, start ingestion and display the result. |
| Ask RAG | `/ui/chat` | Load collections and problem types, submit a question and show the answer, confidence, fallback information and sources. |
| API Docs | `/docs` | Interactive Swagger interface generated by FastAPI for direct API requests. |

### Frontend files

| File / template | Responsibility |
| --- | --- |
| Overview HTML template | Defines the landing page. |
| Documents HTML template | Defines the upload and ingestion form and result area. |
| Ask RAG HTML template | Defines the question form, dropdowns, Top K input and answer/source sections. |
| `app.js` (static asset) | Handles upload and ingestion (`handleUpload()`), question submission (`handleChat()`), dynamic dropdowns (`loadCollections()`, `loadProblemTypes()`), JSON responses, error messages and result rendering. |
| `style.css` (static asset) | Shared styles for navigation, cards, forms, buttons, results and status messages. |

The exact HTML filenames and physical static/template directories are not confirmed. The verified static asset names are `app.js` and `style.css`.

## 4. `data/` — Documents and intermediate files

| Path | Responsibility |
| --- | --- |
| `data/uploads/` | Original uploaded documents. |
| `data/processed/` | Intermediate processing output used by embedding and indexing. |
| `data/processed/chunks.json` | Extracted text chunks with metadata. |
| `data/processed/chunks_with_embeddings.json` | Chunks with metadata and embedding vectors. |

The intermediate JSON files are not the primary retrieval database and may be overwritten during processing.

## 5. `vector_db/` — Persistent vector storage

`vector_db/chroma/` is the documented ChromaDB storage path, configurable through `CHROMA_DB_PATH`.

Each collection stores chunk IDs, text, embeddings and metadata (`source_file`, `document_type`, `problem_type`, `access_level`, `chunk_index`). Collection names and unique problem types are read directly from ChromaDB for the Ask RAG dropdowns.

## 6. `tests/` — Automated tests

Pytest checks API contracts and processing stages. Fixtures create temporary files and storage; RAG tests mock the external LLM and query embeddings while exercising real ChromaDB retrieval.

| File | Responsibility |
| --- | --- |
| `conftest.py` | Shared fixtures for temporary documents, isolated storage and indexed test collections. |
| `test_health.py` | Health endpoint. |
| `test_upload.py` | Valid uploads, unsupported formats and empty files. |
| `test_extract_text.py` | Text extraction and missing files. |
| `test_chunk.py` | Chunk creation, metadata and invalid document/access types. |
| `test_embedding.py` | Embedding generation, vector size and output file. |
| `test_index.py` | Chroma indexing and stored text, metadata and vectors. |
| `test_ingest.py` | Full document ingestion pipeline. |
| `test_search.py` | Search results, category filtering and access-level filtering. |
| `test_rag.py` | Strict, fallback, not-found and access-level boundary scenarios. |
| `test_collections.py` | Collection listing, updates and empty database. |
| `test_problem_types.py` | Unique category listing, updates and empty collection. |
| `test_validation.py` | Invalid access levels, Top K limits, missing fields and incorrect JSON field types. |

The original test archive also contained `test_chat.py` for the older `/chat/ask` endpoint. Whether that legacy file remains in the current repository is not confirmed.

Run tests from the project root:

```bash
python -m pytest -v
```

## 7. `docs/` — Project documentation

| File | Responsibility |
| --- | --- |
| `architecture.md` | English architecture and file responsibilities. |
| `architecture_ru.md` | Russian version of the architecture. |
| `rag_pipeline.md` | Document ingestion and RAG retrieval/generation flow. |
| `api_examples.md` | API requests, responses and demonstration sequence. |

## 8. How the layers connect

**Documents page**

```text
Upload form → app.js → POST /documents/upload → document_service → data/uploads/
Ingest JSON → documents router → IngestRequest → document_ingestion_service
→ chunk_service → text_extraction_service → embedding_service → vector_store_service → ChromaDB
```

**Ask RAG page**

```text
app.js → GET /documents/collections and /documents/problem-types → ChromaDB
Question JSON → chat router → RagAskRequest → rag_service
→ retrieval_service → embedding_service + vector_store_service → ChromaDB
→ rag_prompt → llm_service → OpenAI API → answer + sources → app.js
```

Strict retrieval filters by collection, problem type and access level. Fallback removes only the problem-type filter; it retains the collection and exact access level. Low confidence in both searches produces `not_found` without an LLM call.

## 9. Configuration and access boundary

The `.env` configuration supplies model settings, storage paths, chunk settings and retrieval thresholds. `LLM_API_KEY` is not returned by `GET /health/config`.

The current application uses `public` and `private` as metadata filters, not authenticated user permissions. Users can supply an access level in the request; authentication and role-based authorization are not part of this version.
