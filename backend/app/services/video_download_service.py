
import os
import uuid

from pathlib import Path
from yt_dlp import YoutubeDL


# Directory to store temporary audio files
BASE_DIR = Path(__file__).resolve().parents[2]

TEMP_AUDIO_DIR = BASE_DIR / "storage" / "temp_audio"

TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def download_video_audio(video_url: str) -> dict:
    """
    Download audio from a video URL.

    Returns:
        {
            "audio_path": "...",
            "title": "...",
            "duration": 120
        }
    """

    # Generate a unique filename
    file_id = str(uuid.uuid4())

    output_template = str(
        TEMP_AUDIO_DIR / f"{file_id}.%(ext)s"
    )

    ydl_options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "verbose": True,
        "overwrites": True,
        "continuedl": False,
        "retries": 3,
        "fragment_retries": 3,
        "extractor_retries": 3,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    try:

        with YoutubeDL(ydl_options) as ydl:

            info = ydl.extract_info(video_url, download=False)

            print("Video title:", info.get("title"))
            print("Video duration:", info.get("duration"))
            print("Selected formats:")

            formats = info.get("formats", [])

            for fmt in formats:
                if fmt.get("acodec") != "none":
                    print({
                        "format_id": fmt.get("format_id"),
                        "ext": fmt.get("ext"),
                        "acodec": fmt.get("acodec"),
                        "protocol": fmt.get("protocol"),
                    })

            ydl.download([video_url])
            audio_path = TEMP_AUDIO_DIR / f"{file_id}.mp3"

            if not audio_path.exists():
                raise FileNotFoundError(
                    f"Audio file was not created: {audio_path}"
                )

            print("Audio downloaded:", audio_path)
            print("Audio size:", audio_path.stat().st_size)

            return {
                "audio_path": str(audio_path),
                "title": info.get("title"),
                "duration": info.get("duration")
            }

    except Exception as e:

        raise RuntimeError(
            f"Video audio download failed: {str(e)}"
        ) from e


import subprocess
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

TEMP_AUDIO_DIR = BASE_DIR / "storage" / "temp_audio"
TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def extract_audio_from_video(video_path: str) -> str:
    video_file = Path(video_path)

    if not video_file.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    audio_path = TEMP_AUDIO_DIR / f"{uuid.uuid4()}.mp3"
    
    command = [
        "ffmpeg",
        "-i", str(video_file),
        "-vn",
        "-acodec", "libmp3lame",
        "-q:a", "2",
        "-y",
        str(audio_path),
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
        print("FFmpeg extraction successful")
        print("Audio path:", audio_path)
        print("Audio exists:", audio_path.exists())
        print("Audio size:", audio_path.stat().st_size if audio_path.exists() else 0)
        return audio_path

    except subprocess.CalledProcessError as error:
        print("FFmpeg error:", error.stderr)
        raise RuntimeError(
            f"Audio extraction failed: {error.stderr}"
        ) from error
