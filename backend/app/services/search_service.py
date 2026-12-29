
from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.embedding_service import generate_query_embedding



def search_similar_chunks(
    db: Session,
    query: str,
    owner_id: int,
    document_id: int,
    limit: int = 5
):

    # Convert user question into an embedding
    query_embedding = generate_query_embedding(query)

    # Calculate cosine distance and find nearest chunks
    results = (
        db.query(
            DocumentChunk,
            DocumentChunk.embedding.cosine_distance(
                query_embedding
            ).label("distance"),
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .filter(Document.owner_id == owner_id)
        .filter(DocumentChunk.document_id == document_id)
        .order_by("distance")
        .limit(limit)
        .all()
    )

    return results

