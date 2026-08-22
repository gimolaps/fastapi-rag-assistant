from fastapi import APIRouter
from src.services.rag_service import rag_answer
from src.api.schemas.schemas import ChatRequest, ChatResponse, SearchResponse, SearchRequest, RagAskResponse, RagAskRequest
from src.services.retrieval_service import retrieve_chunks


router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)


@router.post("/ask", response_model=ChatResponse)
def ask_question(request: ChatRequest):
    return ChatResponse(
        answer="TEST ANSWER",
        category=request.category,
        sources=[]
    )


@router.post("/search", response_model=SearchResponse)
def chat_search(request: SearchRequest):
    return retrieve_chunks(
        request.question,
        request.problem_type,
        request.access_level,
        request.top_k,
        request.collection_name
    )


@router.post("/ask-rag", response_model=RagAskResponse)
def chat_ask(request: RagAskRequest):
    return rag_answer(
        request.question,
        request.problem_type,
        request.access_level,
        request.top_k,
        request.collection_name
    )
