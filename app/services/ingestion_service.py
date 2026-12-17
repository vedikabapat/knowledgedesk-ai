
from app.services.text_extraction_service import extract_pages
from app.services.chunking_service import split_text
from app.services.embedding_service import generate_embeddings


def prepare_document_chunks(file_path: str) -> list[dict]:
    pages = extract_pages(file_path)

    all_chunks = []

    # Split each page separately to preserve its page number.
    for page in pages:
        chunks = split_text(page["text"])

        for chunk in chunks:
            all_chunks.append({
                "content": chunk,
                "page_number": page["page_number"]
            })

    if not all_chunks:
        return []

    # Generate embeddings for all chunks.
    texts = [item["content"] for item in all_chunks]
    embeddings = generate_embeddings(texts)

    return [
        {
            "content": item["content"],
            "embedding": embedding,
            "page_number": item["page_number"]
        }
        for item, embedding in zip(all_chunks, embeddings)
    ]
