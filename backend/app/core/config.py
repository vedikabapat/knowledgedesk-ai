
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]



class Settings(BaseSettings):

    # Application settings
    app_name: str = "KnowledgeDesk AI"
    environment: str = "development"
    debug: bool = True

    # Database settings
    database_url: str

    # Security settings
    secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)

    groq_api_key: str
    groq_model: str = "openai/gpt-oss-20b"
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    rag_minimum_similarity: float = 0.25

settings = Settings()
