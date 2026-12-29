
from fastapi import APIRouter
from app.api import auth
from app.api.v1 import documents
from app.api.v1 import rag
from app.api.v1 import videos

api_router = APIRouter()

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)
api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["Documents"]
)
api_router.include_router(
    videos.router,
    prefix="/videos",
    tags=["Videos"]
)


api_router.include_router(rag.router, prefix="/rag", tags=["RAG"])