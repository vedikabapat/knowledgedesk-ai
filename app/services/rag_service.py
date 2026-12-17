
from sqlalchemy.orm import Session

from app.services.search_service import search_similar_chunks
from app.services.llm_service import generate_response


def generate_rag_answer(
    db: Session,
    question: str,
    owner_id: int,
    limit: int = 5,
):
    # 1. Retrieve relevant chunks from the user's documents
    results = search_similar_chunks(
        db=db,
        query=question,
        owner_id=owner_id,
        limit=limit,
    )

    # 2. Handle cases where no documents are available
    if not results:
        return {
            "answer": "I couldn't find relevant information in your uploaded documents.",
            "sources": [],
        }

    # 3. Build context from retrieved chunks
    context_parts = []
    sources = []

    MIN_SIMILARITY = 0.40

    for chunk, distance in results:
        similarity = max(0.0, min(1.0, 1.0 - float(distance)))

        if similarity < MIN_SIMILARITY:
            continue

        context_parts.append(
            f"Document: {chunk.document.filename}\n"
            f"Content: {chunk.content}"
        )

        sources.append({
            "document_id": chunk.document_id,
            "filename": chunk.document.filename,
            "chunk_id": chunk.id,
            "page_number": chunk.page_number,
            "page_url": (
                f"/api/v1/documents/{chunk.document_id}/download"
                f"#page={chunk.page_number}"
                if chunk.page_number is not None
                else None
            ),
            "similarity": round(similarity, 4),
        })

    if not context_parts:
        return {
            "answer": "I couldn't find sufficiently relevant information in your uploaded documents.",
            "sources": [],
        }
    context = "\n\n".join(context_parts)

    # 4. Prepare the RAG prompt
    prompt = f"""
You are KnowledgeDesk AI, a document-based knowledge assistant.

Instructions:
1. Answer using only the supplied document context.
2. Do not invent facts or add unsupported information.
3. If the context does not contain the answer, say so clearly.
4. Explain information in simple, understandable language.
5. Distinguish educational information from professional advice.
6. For medical or veterinary topics, do not prescribe
   medications, dosages, or treatments.
   Recommend consulting a qualified professional.
7. Use source references such as [Source 1] when appropriate.

Document Context:
{context}

User Question:
{question}

Answer:
"""

    # 5. Generate the answer using Groq
    answer = generate_response(prompt)

    return {
        "answer": answer,
        "sources": sources,
    }
