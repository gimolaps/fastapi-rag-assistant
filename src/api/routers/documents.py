from pathlib import Path
import json

from fastapi import APIRouter, UploadFile

from src.api.schemas.schemas import (
    DocumentUploadResponse,
    TextExtractionResponse,
    TextExtractionRequest,
    ChunkResponse,
    ChunkRequest,
    EmbeddingResponse,
    EmbeddingRequest,
    IndexResponse,
    IndexRequest,
    IngestResponse,
    IngestRequest,
    CollectionsResponse,
    ProblemTypesResponse
)
from src.services.document_service import document_service_file_upload
from src.services.text_extraction_service import text_extraction_by_path
from src.services.chunk_service import text_chunking_metadata
from src.services.embedding_service import add_embeddings_to_chunks
from src.services.document_ingestion_service import ingest_document
from src.services.vector_store_service import (
    index_chunks, get_collections, get_problem_types)

from src.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    CHUNKS_WITH_EMBEDDINGS_JSON,
    EMBEDDING_MODEL_NAME
)


router = APIRouter(
    prefix="/documents",
    tags=["documents"]
)


@router.post("/upload", response_model=DocumentUploadResponse)
async def file_upload(file: UploadFile):
    return await document_service_file_upload(file)


@router.post("/extract-text", response_model=TextExtractionResponse)
async def text_extraction(file: TextExtractionRequest):
    return text_extraction_by_path(file.file_path)


@router.post("/chunk", response_model=ChunkResponse)
async def text_chunking(request: ChunkRequest):
    chunks = text_chunking_metadata(
        request.file_path,
        request.document_type,
        request.problem_type,
        request.access_level
    )

    return {
        "filename": Path(request.file_path).name,
        "chunks_created": len(chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "status": "chunked",
        "preview": chunks
    }


@router.post("/embed", response_model=EmbeddingResponse)
async def chunk_embedding(request: EmbeddingRequest):
    add_embeddings_to_chunks(request.chunks_path)

    with open(
        CHUNKS_WITH_EMBEDDINGS_JSON,
        "r",
        encoding="utf-8"
    ) as f:
        chunks = json.load(f)

    chunks_embedded = len(chunks)
    embedding_size = len(chunks[0]["embedding"])

    return {
        "chunks_embedded": chunks_embedded,
        "embedding_model": EMBEDDING_MODEL_NAME,
        "embedding_size": embedding_size,
        "output_path": str(CHUNKS_WITH_EMBEDDINGS_JSON),
        "status": "embedded"
    }


@router.post("/index", response_model=IndexResponse)
def index_chunks_endpoint(request: IndexRequest):
    return index_chunks(
        request.embeddings_path,
        request.collection_name
    )


@router.post("/ingest", response_model=IngestResponse)
def ingest_document_endpoint(request: IngestRequest):
    return ingest_document(
        request.file_path,
        request.document_type,
        request.problem_type,
        request.access_level,
        request.collection_name
    )


@router.get("/collections", response_model=CollectionsResponse)
def collections_endpoint():
    return {
        "collections": get_collections()
    }


@router.get("/problem-types", response_model=ProblemTypesResponse)
def problem_types_endpoint(collection_name: str):
    return {
        "collection_name": collection_name,
        "problem_types": get_problem_types(collection_name)
    }
