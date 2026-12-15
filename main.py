
from fastapi import FastAPI
from app.api import health, auth

app = FastAPI(
    title="KnowledgeDesk AI",
    description="Enterprise Document Intelligence Platform",
    version="1.0.0"
)
app.include_router(health.router)
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
@app.get("/")
def home():
    return {
        "message": "Welcome to KnowledgeDesk AI",
        "status": "Running"
    }
