from fastapi import FastAPI

from app.core.config import settings
from app.api.health import router as health_router
from app.api.v1.router import api_router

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