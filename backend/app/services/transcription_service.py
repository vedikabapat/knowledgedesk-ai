
from pathlib import Path
from faster_whisper import WhisperModel
import os

# Model configuration
MODEL_SIZE = "small"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"


# Load model only once and reuse it
_whisper_model = None


def get_whisper_model():

    global _whisper_model

    if _whisper_model is None:

        print(f"Loading Whisper model: {MODEL_SIZE}")

        _whisper_model = WhisperModel(
            MODEL_SIZE,
            device=DEVICE,
            compute_type=COMPUTE_TYPE,
            cpu_threads=min(os.cpu_count() or 4, 4),
            num_workers=1
        )

        print("Whisper model loaded.")

    return _whisper_model


def transcribe_audio(
    audio_path: str,
    language: str = None
) -> dict:
    """
    Convert audio into text with timestamps.

    Args:
        audio_path: Path to audio file.
        language: Optional language code, e.g. "en", "hi", "mr".

    Returns:
        Dictionary containing transcript and timestamped segments.
    """

    audio_file = Path(audio_path)

    # Check whether audio file exists
    if not audio_file.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    try:
        model = get_whisper_model()
        # Generate transcription
        segments, info = model.transcribe(
            audio_path,
            language=None,
            beam_size=1,
            vad_filter=True,
            condition_on_previous_text=False
        )

        transcript_segments = []
        full_transcript = []
        #print(f"Segment count {len(segments)}")
        # Process each segment
        for segment in segments:

            text = segment.text.strip()

            if not text:
                continue

            segment_data = {
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "text": text
            }

            transcript_segments.append(segment_data)
            full_transcript.append(text)

        # Combine all segments into one transcript
        transcript_text = " ".join(full_transcript)
        print(f"transcript_text {transcript_text}")
        return {
            "transcript": transcript_text,
            "segments": transcript_segments,
            "language": info.language,
            "language_probability": round(
                info.language_probability, 4
            ),
            "duration": round(info.duration, 2)
        }

    except Exception as e:
        raise RuntimeError(
            f"Audio transcription failed: {str(e)}"
        ) from e
