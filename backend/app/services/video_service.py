
from app.services.video_chunking_service import split_transcript_segments
from app.services.embedding_service import generate_embeddings


def prepare_video_chunks(
    segments: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[dict]:

    # Step 1: Split timestamped transcript into chunks
    chunks = split_transcript_segments(
        segments,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    if not chunks:
        return []

    # Step 2: Extract text from each chunk
    texts = [chunk["text"] for chunk in chunks]

    # Step 3: Generate embeddings using the existing model
    embeddings = generate_embeddings(texts)

    # Step 4: Combine text, embeddings and timestamps
    prepared_chunks = []

    for chunk, embedding in zip(chunks, embeddings):
        prepared_chunks.append({
            "content": chunk["text"],
            "embedding": embedding,
            "start_time": chunk["start_time"],
            "end_time": chunk["end_time"],
        })

    return prepared_chunks
