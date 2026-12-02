from pydantic import BaseModel, Field
from typing import Literal
from src.config import DEFAULT_COLLECTION_NAME
AccessLevel = Literal["public", "private"]


class ChatRequest(BaseModel):
    question: str
    category: str


class ChatResponse(BaseModel):
    answer: str
    category: str
    sources: list


class DocumentUploadResponse(BaseModel):
    file_name: str
    file_path: str
    status: str


class TextExtractionRequest(BaseModel):
    file_path: str


class TextExtractionResponse(BaseModel):
    filename: str
    file_type: str
    text_length: int
    pages_count: int | None
    file_text: str


class ChunkRequest(BaseModel):
    file_path: str
    document_type: str
    problem_type: str
    access_level: AccessLevel


class ChunkResponse(BaseModel):
    filename: str
    chunks_created: int
    chunk_size: int
    chunk_overlap: int
    status: str
    preview: list


class EmbeddingRequest(BaseModel):
    chunks_path: str


class EmbeddingResponse(BaseModel):
    chunks_embedded: int
    embedding_model: str
    embedding_size: int
    output_path: str
    status: str


class SearchRequest(BaseModel):
    question: str
    problem_type: str
    access_level: AccessLevel
    top_k: int = Field(default=3, ge=1, le=20)
    collection_name: str = DEFAULT_COLLECTION_NAME


class SearchResult(BaseModel):
    chunk_id: str
    score: float
    text_preview: str
    source_file: str
    document_type: str
    problem_type: str
    access_level: AccessLevel


class SearchResponse(BaseModel):
    question: str
    problem_type: str
    top_k: int
    results: list[SearchResult]
    confidence: str
    status: str


class RagAskRequest(BaseModel):
    question: str
    problem_type: str
    access_level: AccessLevel
    top_k: int = Field(default=3, ge=1, le=20)
    collection_name: str = DEFAULT_COLLECTION_NAME


class CollectionsResponse(BaseModel):
    collections: list[str]


class ProblemTypesResponse(BaseModel):
    collection_name: str
    problem_types: list[str]


class RagSource(BaseModel):
    chunk_id: str
    score: float
    source_file: str
    problem_type: str


class RagAskResponse(BaseModel):
    question: str
    answer: str
    confidence: str
    selected_problem_type: str
    used_problem_type: str | None
    used_chunks: int
    sources: list[RagSource]
    status: str
    message: str | None


class IndexRequest(BaseModel):
    embeddings_path: str
    collection_name: str = DEFAULT_COLLECTION_NAME


class IndexResponse(BaseModel):
    collection_name: str = DEFAULT_COLLECTION_NAME
    indexed_chunks: int
    vector_db_path: str
    status: str


class IngestRequest(BaseModel):
    file_path: str
    document_type: str
    problem_type: str
    access_level: AccessLevel
    collection_name: str = DEFAULT_COLLECTION_NAME


class IngestResponse(BaseModel):
    filename: str
    document_type: str
    problem_type: str
    access_level: AccessLevel
    chunks_created: int
    chunks_indexed: int
    embedding_model: str
    embedding_size: int
    collection_name: str = DEFAULT_COLLECTION_NAME
    status: str
