
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

from sqlalchemy.orm import Session

from app.services.search_service import search_similar_chunks
from app.services.llm_service import generate_response
from app.core.config import settings


def format_video_time(seconds):
    """Convert seconds into HH:MM:SS or MM:SS."""
    if seconds is None:
        return None

    seconds = int(seconds)

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining_seconds = seconds % 60

    if hours:
        return f"{hours:02}:{minutes:02}:{remaining_seconds:02}"

    return f"{minutes:02}:{remaining_seconds:02}"


def build_video_timestamp_url(video, start_time):
    """Build a URL that opens a video at the relevant timestamp."""

    if start_time is None:
        return video.source_url or (
            f"/api/v1/documents/{video.id}/download"
        )

    seconds = int(start_time)

    # Uploaded video: use the authenticated download endpoint.
    if video.source_type == "video":
        return (
            f"/api/v1/documents/{video.id}/download"
            f"#t={seconds}"
        )

    # Video URL: add YouTube-style timestamp parameter.
    if video.source_type == "video_url" and video.source_url:
        parts = urlsplit(video.source_url)

        query_params = dict(parse_qsl(parts.query))
        query_params["t"] = f"{seconds}s"

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            parts.path,
            urlencode(query_params),
            parts.fragment
        ))

    return video.source_url


def generate_rag_answer(
    db: Session,
    question: str,
    owner_id: int,
    document_id: int,
    limit: int = 5,
):
    # 1. Retrieve relevant chunks
    results = search_similar_chunks(
        db=db,
        query=question,
        owner_id=owner_id,
        document_id=document_id,
        limit=limit,
    )

    if not results:
        return {
            "answer": "I couldn't find relevant information in your uploaded documents.",
            "sources": [],
        }

    # 2. Build context and sources
    context_parts = []
    sources = []

    for chunk, distance in results:

        similarity = max(0.0, min(1.0, 1.0 - float(distance)))

        if similarity < settings.rag_minimum_similarity:
            continue

        document = chunk.document

        context_parts.append(
            f"Document: {document.filename}\n"
            f"Content: {chunk.content}"
        )

        source = {
            "document_id": chunk.document_id,
            "filename": document.filename,
            "chunk_id": chunk.id,
            "source_type": document.source_type,
            "similarity": round(similarity, 4),
        }

        # 3. PDF/document source
        if document.source_type not in ["video", "video_url"]:

            source.update({
                "page_number": chunk.page_number,
                "page_url": (
                    f"/api/v1/documents/{chunk.document_id}/download"
                    f"#page={chunk.page_number}"
                    if chunk.page_number is not None
                    else None
                ),
            })

        # 4. Video source
        else:

            start_time = chunk.start_time
            end_time = chunk.end_time

            source.update({
                "start_time": start_time,
                "end_time": end_time,
                "timestamp_label": format_video_time(start_time),
                "video_url": build_video_timestamp_url(
                    document,
                    start_time
                ),
            })
        print("========== VIDEO SOURCE DEBUG ==========")
        print("Document ID:", document.id)
        print("Source Type:", document.source_type)
        print("Source URL:", document.source_url)
        print("Chunk ID:", chunk.id)
        print("Start Time:", chunk.start_time)
        print("End Time:", chunk.end_time)
        print("========================================")
        sources.append(source)

    if not context_parts:
        return {
            "answer": "I couldn't find sufficiently relevant information in your uploaded documents.",
            "sources": [],
        }

    context = "\n\n".join(context_parts)

    print("\n========== CONTEXT SENT TO LLM ==========")
    print(context)
    print("=========================================\n")

    # 5. Prepare RAG prompt
    prompt = f"""
You are KnowledgeDesk AI, a document-based knowledge assistant.

Your task is to answer user questions accurately using the supplied
document context.

Instructions:
1. Use only the supplied document context to answer.
2. Understand the meaning and intent of the user's question.
3. Do not depend on exact keyword matching.
4. Read all supplied context carefully before answering.
5. Identify all relevant information, even if it appears in
   different sections or is expressed using different wording.
6. If the answer is explicitly available in the context,
   answer confidently and directly.
7. If multiple relevant details are available, combine them
   into one clear answer.
8. Never invent facts or add unsupported information.
9. Explain information in simple, understandable language.
10. Distinguish educational information from professional advice.
11. For medical or veterinary topics, do not prescribe
    medications, dosages, or treatments.
    Recommend consulting a qualified professional.
12. Use source references such as [Source 1] when appropriate.

Document Context:
{context}

User Question:
{question}

Answer:
"""

    # 6. Generate answer
    answer = generate_response(prompt)
    print("FINAL RAG SOURCES:", sources)
    return {
        "answer": answer,
        "sources": sources,
    }
