
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.document import RAGRequest, RAGResponse
from app.services.rag_service import generate_rag_answer

router = APIRouter()


@router.post("/ask", response_model=RAGResponse)
def ask_question(
    request: RAGRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    
    result = generate_rag_answer(
        db=db,
        question=request.question,
        owner_id=current_user.id,
        document_id=request.document_id,
        limit=request.limit,
        
    )

    return RAGResponse(
        question=request.question,
        answer=result["answer"],
        sources=result["sources"],
    )
