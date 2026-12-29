
def split_transcript_segments(
    segments: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[dict]:

    chunks = []
    current_segments = []
    current_length = 0

    for segment in segments:
        text = segment["text"].strip()

        if not text:
            continue

        # Finish the current chunk if adding this segment
        # would exceed the configured chunk size.
        if current_segments and current_length + len(text) > chunk_size:
            chunks.append({
                "text": " ".join(s["text"] for s in current_segments),
                "start_time": current_segments[0]["start"],
                "end_time": current_segments[-1]["end"],
            })

            # Keep some previous text for context overlap.
            overlap_segments = []
            overlap_length = 0

            for previous in reversed(current_segments):
                if overlap_length >= chunk_overlap:
                    break

                overlap_segments.insert(0, previous)
                overlap_length += len(previous["text"])

            current_segments = overlap_segments
            current_length = overlap_length

        current_segments.append({
            "text": text,
            "start": segment["start"],
            "end": segment["end"],
        })

        current_length += len(text)

    # Save the final remaining chunk.
    if current_segments:
        chunks.append({
            "text": " ".join(s["text"] for s in current_segments),
            "start_time": current_segments[0]["start"],
            "end_time": current_segments[-1]["end"],
        })

    return chunks
