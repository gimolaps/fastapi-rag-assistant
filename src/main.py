from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from src.api.routers.health import router as health_router
from src.api.routers.chat import router as chat_router
from src.api.routers.documents import router as documents_router
from src.api.routers.ui import router as ui_router
from src.config import PROJECT_DIR


app = FastAPI(
    title="AI Fit RAG Assistant",
    description=(
        "Retrieval-Augmented Generation API for document ingestion, "
        "semantic search and source-grounded LLM answers."
    ),
    version="1.0.0"
)


app.mount(
    "/static",
    StaticFiles(
        directory=str(PROJECT_DIR / "src" / "frontend" / "static")
    ),
    name="static"
)


app.include_router(health_router)
app.include_router(chat_router)
app.include_router(documents_router)
app.include_router(ui_router)
