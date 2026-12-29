from app.services.video_download_service import extract_audio_from_video
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

TEMP_AUDIO_DIR = BASE_DIR / "storage" / "temp_audio"

video_path = BASE_DIR / "backend" / "uploads/f565e111d7854678bddb1e9d6881670a.mp4"

audio_path = extract_audio_from_video(video_path)

print("Audio extracted:", audio_path)