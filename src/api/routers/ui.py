from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from src.config import PROJECT_DIR


router = APIRouter(tags=["frontend"])

templates = Jinja2Templates(
    directory=str(PROJECT_DIR / "src" / "frontend" / "templates")
)


@router.get("/")
def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@router.get("/ui/upload")
def upload_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="upload.html"
    )


@router.get("/ui/chat")
def chat_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="chat.html"
    )
