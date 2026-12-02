# AI Fit RAG Assistant

A FastAPI-based Retrieval-Augmented Generation (RAG) application for document ingestion, semantic search, and source-grounded answers using a local embedding model, ChromaDB, and the OpenAI API.

The project demonstrates the full RAG development lifecycle: document processing, retrieval, generation, evaluation-driven improvements, automated testing, and containerized deployment.

[![CI](https://github.com/gimolaps/fastapi-rag-assistant/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gimolaps/fastapi-rag-assistant/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Tests](https://img.shields.io/badge/Tests-56%20passed-brightgreen)
![Docker](https://img.shields.io/badge/Docker-CPU%20optimized-2496ED)

## Project Highlights

| Metric | Result |
| --- | ---: |
| Automated tests in a Linux Docker container | **56/56 passed** |
| Retrieval Hit Rate@1 | **83.33% → 100%** |
| Retrieval MRR@3 | **0.8333 → 1.0000** |
| Expected API response behavior | **10/12 → 12/12** |
| Docker image disk usage | **10.1 GB → 2.58 GB (−74.46%)** |

Evaluation results are from a small controlled corpus of three documents and twelve questions, including six answerable and six unanswerable questions. The same dataset was used for threshold calibration and final evaluation; these results are not a guarantee of performance on unseen data. Final answer correctness and groundedness were not independently re-scored.

## Application Screenshots

### Overview

![Application overview](docs/screenshots/overview.png)

### Document Ingestion

![Document ingestion](docs/screenshots/document-ingestion.png)

### Source-Grounded RAG Answer

![RAG answer](docs/screenshots/rag-answer.png)

### Insufficient Context Handling

![Insufficient context](docs/screenshots/insufficient-context.png)

### No Relevant Documents

![No relevant documents](docs/screenshots/not-found.png)

### REST API Documentation

![Swagger UI](docs/screenshots/swagger.png)

### GitHub Actions CI

![CI pipeline](docs/screenshots/ci-pipeline.png)

## Features

- Upload and ingest `.txt`, `.md`, and `.pdf` documents.
- Extract text, split it into overlapping chunks, and attach source metadata.
- Generate local 384-dimensional embeddings with `all-MiniLM-L6-v2` (default model).
- Store embeddings and metadata in persistent ChromaDB collections using cosine similarity.
- Retrieve chunks using collection, problem-type, and access-level filters.
- Retry low-confidence retrieval across categories while preserving the original collection and access level.
- Generate answers from retrieved context using the OpenAI API and return source metadata with similarity scores.
- Validate JSON returned by the LLM and distinguish successful answers from insufficient-context refusals.
- Explore the knowledge base through a browser UI, REST API, and interactive Swagger documentation.
- Evaluate retrieval, response behavior, threshold calibration, and latency through reproducible scripts.
- Run a CPU-optimized Docker image with persistent storage, health checks, and a GitHub Actions CI workflow.

## Architecture

```mermaid
flowchart TD
    A[Upload document] --> B[Text extraction]
    B --> C[Chunking and metadata]
    C --> D[Local embeddings]
    D --> E[(ChromaDB)]
    F[User question] --> G[Query embedding]
    G --> H[Strict vector search]
    E --> H
    H --> I{Confidence sufficient?}
    I -->|Yes| L[Build context and prompt]
    I -->|No| J[Fallback search: same collection and access level]
    E --> J
    J --> K{Confidence sufficient?}
    K -->|No| N[not_found: no LLM call]
    K -->|Yes| L
    L --> M[OpenAI API]
    M --> P[Parse and validate JSON]
    P --> Q{Answerable?}
    Q -->|Yes| R[Answer and sources]
    Q -->|No| S[insufficient_context]
    P -->|Invalid output| T[HTTP 502]
```

Uploaded documents are indexed, not used to fine-tune or retrain the LLM. Context is retrieved dynamically for each request. Embeddings are generated locally; the question and retrieved context are sent to the configured external LLM provider when generation is required.

### Retrieval and response handling

Strict search uses the selected `collection_name`, `problem_type`, and exact `access_level`. Fallback removes only the `problem_type` restriction. Neither the collection nor the access-level filter is broadened.

| Best cosine similarity score | Confidence |
| --- | --- |
| `>= 0.70` | `high` |
| `>= 0.30` and `< 0.70` | `medium` |
| `< 0.30` or no results | `low` |

These thresholds are configurable. Confidence is a heuristic based on the best retrieval score, not a calibrated probability that an answer is correct.

| RAG status | Meaning |
| --- | --- |
| `answered` | Answer generated from strict retrieval. |
| `answered_with_fallback` | Answer generated after expanding the category search. |
| `not_found` | Neither search produced sufficiently relevant context; the LLM is not called. |
| `insufficient_context` | Context was retrieved, but the LLM reported that it did not contain enough information. |

The LLM is instructed to produce JSON containing `answerable` (boolean) and `answer` (non-empty string). The backend parses and validates the response before assigning the API status. Malformed JSON or an invalid response structure produces HTTP 502. This is prompt-based JSON generation with backend validation, not provider-enforced JSON Schema generation.

## Tech Stack

| Layer | Technologies |
| --- | --- |
| API | Python 3.11, FastAPI, Pydantic, Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Document processing | pypdf, custom text chunking |
| Embeddings | Sentence Transformers, PyTorch CPU, NumPy |
| Vector storage | ChromaDB, cosine similarity |
| Generation | OpenAI Python SDK, RAG prompt, validated JSON output |
| Testing & evaluation | pytest, httpx, custom evaluation scripts |
| Infrastructure | Docker, Docker Compose, GitHub Actions |
| Configuration | python-dotenv, environment variables |

## Quick Start with Docker (recommended)

**Prerequisites:** Git, Docker with Docker Compose, and an OpenAI API key with access to the configured LLM. Internet access is needed to install dependencies, download model weights on first use, and call the external LLM.

Clone the repository:

```bash
git clone https://github.com/gimolaps/fastapi-rag-assistant.git
cd fastapi-rag-assistant
```

Create a local `.env` file from the template:

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# Linux / macOS
cp .env.example .env
```

Edit `.env`, set `LLM_API_KEY` and a supported `LLM_MODEL_NAME`, and retain container-compatible paths. Never commit the real `.env` file.

Build and start the application:

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f rag-api
```

The first startup may download the embedding model. Once the service is ready, open:

| Interface | URL |
| --- | --- |
| Overview | http://localhost:8003/ |
| Documents | http://localhost:8003/ui/upload |
| Ask RAG | http://localhost:8003/ui/chat |
| Swagger UI | http://localhost:8003/docs |
| Health check | http://localhost:8003/health |

The Compose configuration publishes the application on loopback port `8003` and maps it to port `8000` inside the container.

### Persistent storage

| Named volume | Container path | Contents |
| --- | --- | --- |
| `rag_data` | `/app/data` | Uploaded documents and intermediate processing files |
| `chroma_data` | `/app/vector_db/chroma` | Indexed vectors, documents, and metadata |
| `model_cache` | `/app/model_cache` | Downloaded embedding model files |

Update the application after changing code:

```bash
docker compose up -d --build
```

After editing environment variables:

```bash
docker compose up -d --force-recreate
```

Stop and remove the container while retaining named volumes:

```bash
docker compose down
```

**Warning:** `docker compose down -v` deletes the named volumes, including indexed data and the model cache.

## Local Development (without Docker)

Use Python 3.11 and create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or on Linux / macOS:

```bash
source .venv/bin/activate
```

Install dependencies, create `.env` from `.env.example`, and set the model and API key as described above.

```bash
python -m pip install -r requirements.txt
python -m uvicorn src.main:app --reload
```

The local application is available at http://127.0.0.1:8000/docs. Docker is the recommended reproducible CPU-only environment; the local installation may resolve a different PyTorch build depending on the platform.

## Configuration

Use [`.env.example`](.env.example) as the configuration template and [`src/config.py`](src/config.py) as the source of runtime settings.

| Setting | Purpose |
| --- | --- |
| `LLM_API_KEY` | Secret key for the OpenAI API |
| `LLM_MODEL_NAME` | Configured generation model |
| `EMBEDDING_MODEL_NAME` | Local embedding model (default: `sentence-transformers/all-MiniLM-L6-v2`) |
| `CHROMA_DB_PATH` | Persistent vector database directory |
| `DEFAULT_COLLECTION_NAME` | Default ChromaDB collection |
| `CHUNK_SIZE`, `CHUNK_OVERLAP` | Character-based chunking settings |
| `HIGH_CONFIDENCE_THRESHOLD` | High-confidence boundary (`0.70` in the evaluation) |
| `MEDIUM_CONFIDENCE_THRESHOLD` | Minimum accepted score (`0.30` after calibration) |
| `UPLOAD_DIR` | Document upload directory |
| `CHUNKS_JSON`, `CHUNKS_WITH_EMBEDDINGS_JSON` | Intermediate processing output paths |

When using Docker, keep storage paths consistent with the named volume mount points. The actual configured paths and chunk sizes should match the project configuration rather than an arbitrary example.

## Demo: Document to Answer

1. Open the **Documents** page and upload `evaluation/documents/api_errors.txt`.
2. Ingest it using the following metadata:

   | Field | Value |
   | --- | --- |
   | Document type | `technical_doc` |
   | Problem type | `it_support` |
   | Access level | `public` |
   | Collection | `demo` |

3. Open **Ask RAG**, select `demo` and `it_support`, set access level to `public`, and set Top K to `3`.
4. Ask a question such as `What does HTTP 401 mean?`. Inspect the answer, status, confidence, and returned sources.
5. Try `What happens when a client exceeds the API rate limit?`, `What does HTTP 500 mean?`, and `How to cook a chocolate cake?` to explore answer and refusal behavior. Outputs may vary with the retrieval context and LLM.

The same workflow can be performed through Swagger or REST requests.

## REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Basic health check |
| GET | `/health/config` | Runtime configuration without the API key |
| POST | `/documents/upload` | Upload a supported file (multipart field `file`) |
| POST | `/documents/ingest` | Run extraction, chunking, embedding, and indexing |
| POST | `/documents/extract-text` | Extract document text |
| POST | `/documents/chunk` | Create chunks and metadata |
| POST | `/documents/embed` | Generate embeddings for saved chunks |
| POST | `/documents/index` | Index embedded chunks in ChromaDB |
| GET | `/documents/collections` | List existing collections |
| GET | `/documents/problem-types` | List categories for a specified collection |
| POST | `/chat/search` | Semantic search with filters and confidence gating |
| POST | `/chat/ask-rag` | Generate a context-based answer and return sources |
| POST | `/chat/ask` | Legacy demo chat endpoint |

### Example RAG request

`POST /chat/ask-rag`

```json
{
  "question": "What does HTTP 401 mean?",
  "collection_name": "demo",
  "problem_type": "it_support",
  "access_level": "public",
  "top_k": 3
}
```

The RAG response includes the question, answer, confidence, selected and used problem types, number of used chunks, source metadata, status, and an optional message. The `demo` collection must exist before sending this request.

Supported access-level values are `public` and `private`. Top K accepts integers from 1 to 20, with a default of 3. Use Swagger to inspect exact request and response schemas.

## Testing and Continuous Integration

Run tests locally:

```bash
python -m pytest -v
```

Or inside the running Compose service:

```bash
docker compose exec rag-api python -m pytest -v
```

**Recorded result:** 56 tests passed in 2.64 seconds in the CPU-optimized Linux Docker container.

Coverage includes document upload validation, text extraction, chunking, embeddings, vector indexing, full ingestion, collection/category discovery, request validation, strict and fallback retrieval, access-level filtering, insufficient-context handling, and malformed LLM responses.

The tests use isolated temporary storage and mocked LLM calls where appropriate, rather than relying on live generation or an existing knowledge base. Embedding tests use the local model; a clean environment may need to download it.

The [GitHub Actions workflow](.github/workflows/ci.yml) is configured to run on pushes, pull requests, and manual dispatches. It builds the Docker image, verifies CPU-only PyTorch, and executes the test suite inside the image. Live RAG evaluation is intentionally separate from CI because it uses the external LLM API and may incur costs.

## RAG Evaluation

### Methodology

The evaluation corpus contains three short IT support documents. The dataset includes six answerable questions with reference answers and expected sources, and six questions that cannot be answered from the corpus. It measures source retrieval, expected response/refusal statuses, and latency.

| Metric | Baseline | Final |
| --- | ---: | ---: |
| Hit Rate@1 | 83.33% | 100% |
| Hit Rate@3 | 83.33% | 100% |
| MRR@3 | 0.8333 | 1.0000 |
| Answer Rate | 83.33% | 100% |
| Source Hit Rate | 83.33% | 100% |
| API Abstention Accuracy | 83.33% | 100% |
| Correct Behavior Rate | 83.33% (10/12) | 100% (12/12) |
| Mean answer latency | 1.4950 s | 1.0525 s |

Answer Rate and Correct Behavior Rate measure API status decisions, not factual correctness of generated text. The final evaluator recognizes both `not_found` and `insufficient_context` as refusals. Single-run latency measurements are descriptive, not a statistically established speed improvement.

### Evaluation-driven improvements

- **Threshold calibration:** the correct source for the API rate-limit question ranked first with a cosine score of `0.350748` but was rejected by the original threshold (`0.45`). A seven-threshold experiment selected `0.30`, improving retrieval acceptance F1 from `0.8333` to `0.9231` on the calibration set.
- **Insufficient-context handling:** the HTTP 500 question matched semantically related documents without containing an answer. The LLM refused correctly, but the original backend labeled it `answered`. Validated JSON generation and the new `insufficient_context` status resolved this mismatch in the final run.

### Reproduce the evaluation

Run the local API at `http://127.0.0.1:8000`. Index the three files in `evaluation/documents/` into a collection named `rag_evaluation`, using `technical_doc`, `it_support`, and `public` for the metadata. Run from the repository root:

```bash
python evaluation/evaluate_retrieval.py
python evaluation/evaluate_answers.py
python -m evaluation.calibrate_threshold
```

The first two scripts use HTTP requests against the local API on port `8000`. The calibration script accesses the local embedding and vector-store services directly; use the same local indexed corpus and configuration. If evaluating the Compose service instead, adjust the HTTP scripts' API URL and ensure the calibration process uses the same indexed data.

Results are written to `evaluation/results/`. Preserve baseline files before rerunning scripts that overwrite results. Answer evaluation calls the real LLM API and may incur costs.

See the [full evaluation report](evaluation/evaluation_report.md) for experiments, failure analysis, manual baseline answer review, and limitations.

## Docker Image Optimization

The initial Linux image installed GPU-enabled PyTorch through Sentence Transformers, despite CUDA being unavailable at runtime. The Dockerfile was updated to install CPU-only PyTorch before the remaining dependencies and validate the resulting PyTorch build.

| Measurement (`docker images`) | Before | After |
| --- | ---: | ---: |
| Disk usage | 10.1 GB | 2.58 GB |
| Content size | 3.34 GB | 544 MB |

Disk usage decreased by approximately **74.46%**, with all 56 automated tests passing in the optimized image. These are reported image sizes, not measurements of actual disk space freed from shared Docker layers.

## Project Structure

```text
.
├── .github/workflows/ci.yml       # Automated build and test workflow
├── src/
│   ├── api/
│   │   ├── routers/               # Health, document, chat and UI endpoints
│   │   └── schemas/               # Pydantic request/response models
│   ├── frontend/
│   │   ├── static/                # JavaScript and CSS
│   │   └── templates/             # Overview, Documents and Ask RAG
│   ├── prompts/                   # RAG prompt construction
│   ├── services/                  # Ingestion, embeddings, retrieval and LLM
│   ├── config.py                  # Environment-based configuration
│   └── main.py                    # FastAPI entry point
├── data/
│   ├── sample/                    # Example documents
│   ├── uploads/                   # Runtime uploads
│   └── processed/                 # Runtime chunk/embedding JSON
├── vector_db/chroma/              # Runtime persistent vector database
├── evaluation/
│   ├── documents/                 # Evaluation corpus
│   ├── dataset.json
│   ├── negative_dataset.json
│   ├── evaluate_retrieval.py
│   ├── evaluate_answers.py
│   ├── calibrate_threshold.py
│   ├── evaluation_report.md
│   └── results/                   # Baseline, calibration and final results
├── tests/                         # Automated regression tests
├── docs/                          # Architecture, pipeline and API examples
├── .env.example                   # Configuration template (no secrets)
├── .gitignore
├── .dockerignore
├── Dockerfile                     # CPU-optimized application image
├── compose.yaml                   # Service, volumes and health check
├── requirements.txt
└── README.md
```

Runtime data directories are generated or populated during use; they are not required to contain an existing database in a clean clone. The real `.env`, uploaded private data, generated processing files, model cache, and vector database should not be committed.

## Limitations and Security

- `public` and `private` are caller-selected metadata filters, not authentication or authorization. The project does not provide production-grade access control.
- Retrieved context is sent to the external LLM provider; do not ingest or query sensitive data without appropriate permission and data handling safeguards.
- The current ingestion pipeline uses shared intermediate JSON files; concurrent ingestion is not established as safe.
- Similarity scores do not guarantee that the retrieved text contains an answer. Model-reported answerability and valid JSON do not guarantee factual correctness.
- The evaluation uses a small calibration dataset without an independent holdout set. Larger corpora, passage-level relevance labels, and independent answer-quality assessment are needed for robust evaluation.
- Docker Compose provides a local deployment configuration, not a managed public production deployment. CI automates build and tests; no continuous deployment to a remote server is claimed.

## Documentation

- [Architecture](docs/architecture.md)
- [Architecture (Russian)](docs/architecture_ru.md)
- [RAG pipeline](docs/rag_pipeline.md)
- [API examples](docs/api_examples.md)
- [Evaluation report](evaluation/evaluation_report.md)

For exact runtime contracts, consult Swagger and the current source code.
