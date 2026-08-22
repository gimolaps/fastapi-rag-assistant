from fastapi import FastAPI
from src.api.routers.health import router as health_router
from src.api.routers.chat import router as chat_router
from src.api.routers.documents import router as documents_router


app = FastAPI()


app.include_router(health_router)
app.include_router(chat_router)
app.include_router(documents_router)
