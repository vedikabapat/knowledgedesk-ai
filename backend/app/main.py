from fastapi import FastAPI

from app.core.config import settings
from app.api.health import router as health_router
from app.api.v1.router import api_router
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request, Query

app = FastAPI(
    title=settings.app_name,
    description="KnowledgeDesk AI API",
    version="1.0.0",
    debug=settings.debug,
    swagger_ui_parameters={
        "persistAuthorization": True
    }
)

app.include_router(health_router)

app.include_router(
    api_router,
    prefix="/api/v1"
)


BASE_DIR = Path(__file__).resolve().parents[2]

templates = Jinja2Templates(
    directory=str(BASE_DIR / "frontend" / "templates")
)

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "frontend" / "static")),
    name="static"
)

@app.get("/", include_in_schema=False)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )

@app.get("/login", include_in_schema=False)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )
@app.get("/register", include_in_schema=False)
def lregister_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )
@app.get("/dashboard", include_in_schema=False)
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )
@app.get("/chat")
def chat_page( request: Request, document_id: int = Query(...)):
    return templates.TemplateResponse(
        request=request,
        name="chat.html",
        context={
            "document_id": document_id
    })
@app.get("/videochat")
def chat_page( request: Request, document_id: int = Query(...)):
    return templates.TemplateResponse(
        request=request,
        name="videochat.html",
        context={
            "document_id": document_id
    })
@app.get("/documents")
async def documents_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="documents.html",
        context={}
    )