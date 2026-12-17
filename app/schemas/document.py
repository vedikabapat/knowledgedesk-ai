
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    limit: int = Field(default=5, ge=1, le=20)
    
class SearchResult(BaseModel):
    document_id: int
    filename: str
    content: str
    similarity: float


class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[SearchResult]
    

class RAGRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    limit: int = Field(default=5, ge=1, le=10)


class RAGSource(BaseModel):
    document_id: int
    filename: str
    chunk_id: int
    page_number: int | None = None
    page_url: str | None = None
    similarity: float



class RAGResponse(BaseModel):
    question: str
    answer: str
    sources: list[RAGSource]
    

