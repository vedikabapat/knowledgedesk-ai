
from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.v1.router import api_router

app = FastAPI(
    title="FastAPI Starter Template",
    description="Reusable FastAPI backend starter",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to FastAPI Starter Template",
        "status": "Running"
    }


app.include_router(health_router)

app.include_router(
    api_router,
    prefix="/api/v1"
)
