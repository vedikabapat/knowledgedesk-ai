from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Form
from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.user import User
from app.services.document_service import save_document
from app.core.dependencies import get_db, get_current_user

from app.schemas.document import DocumentResponse
from pathlib import Path
from fastapi import status
from fastapi.responses import FileResponse

from app.models.document_chunk import DocumentChunk
from app.services.ingestion_service import prepare_document_chunks

from app.schemas.document import SearchRequest, SearchResponse, SearchResult
from app.services.search_service import search_similar_chunks

router = APIRouter(
    dependencies=[Depends(get_current_user)]
)

@router.post("/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    file_name: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    file_path, file_size = await save_document(file)
    print(f"Entered name is {file_name}")
    document = Document(
        filename=file.filename,
        file_path=file_path,
        file_type=file.content_type or "application/octet-stream",
        file_size=file_size,
        owner_id=current_user.id,
        title=file_name,
        source_type="document",
        processing_status="pending",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "message": "Document uploaded successfully",
        "id": document.id,
        "filename": document.filename,
        "file_size": document.file_size,
    }
    

@router.get("/", response_model=List[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    documents = (
        db.query(Document)
        .filter(Document.owner_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": doc.id,
            "title": (
                (doc.title or doc.filename)[:47] + "..."
            ),
            "filename": doc.filename[:20],
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "created_at": doc.created_at,
        }
        for doc in documents
    ]


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    file_path = Path(document.file_path)

    if file_path.exists():
        file_path.unlink()

    db.delete(document)
    db.commit()

    return {"message": "Document deleted successfully"}


@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )
    
    file_path = Path(document.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="File not found on server",
        )

    return FileResponse(
        path=document.file_path,
        media_type="application/pdf",
        filename=document.filename,
        content_disposition_type="inline"
    )

@router.post("/{document_id}/process")
def process_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    
):
    # Find document belonging to the logged-in user
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    try:
        prepared_chunks = prepare_document_chunks(document.file_path)
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not prepared_chunks:
        raise HTTPException(
            status_code=422,
            detail="No readable text found in document",
        )

    try:
        # Remove previous chunks if document is processed again
        db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document.id
        ).delete(synchronize_session=False)

        # Save new chunks and embeddings
        records = [
            DocumentChunk(
                document_id=document.id,
                content=item["content"],
                embedding=item["embedding"],
                page_number=item["page_number"]
            )
            for item in prepared_chunks
        ]

        db.add_all(records)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Document processed successfully",
        "document_id": document.id,
        "total_chunks": len(records),
    }


@router.post("/search", response_model=SearchResponse)
def search_documents(
    request: SearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = search_similar_chunks(
        db=db,
        query=request.query,
        owner_id=current_user.id,
        limit=request.limit,
    )

    search_results = []

    for chunk, distance in results:
        similarity = max(0.0, min(1.0, 1.0 - float(distance)))

        search_results.append(
            SearchResult(
                document_id=chunk.document_id,
                filename=chunk.document.filename,
                content=chunk.content,
                similarity=round(similarity, 4),
            )
        )

    return SearchResponse(
        query=request.query,
        total_results=len(search_results),
        results=search_results,
    )
@router.get("/{document_id}/preview")
def get_document_preview(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return {
        "id": document.id,
        "title": document.title or document.filename,
        "filename": document.filename,
        "source_type": document.source_type,
        "source_url": document.source_url,
        "file_type": document.file_type,
        "processing_status": document.processing_status,
        "duration": document.duration,
    }