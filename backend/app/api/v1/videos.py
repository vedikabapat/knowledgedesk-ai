from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    Form,
    Request, 
    Query
)

from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user

from app.models.document import Document
from app.services.document_service import save_document

from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.user import User

from app.services.video_download_service import (
    download_video_audio,
    extract_audio_from_video,
)

from app.services.transcription_service import transcribe_audio
from app.services.video_service import prepare_video_chunks
import traceback

from fastapi.responses import HTMLResponse

from fastapi import BackgroundTasks
from pathlib import Path

from app.core.database import SessionLocal

router = APIRouter()

ALLOWED_VIDEO_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".webm",
    ".mkv"
}


@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    file_name: str = Form(""),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    import os

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format"
        )

    # Save video using existing document service
    file_path, file_size = await save_document(file)

    # Create database record
    video = Document(
        filename=file.filename,
        file_path=file_path,
        file_type=file.content_type,
        file_size=file_size,
        owner_id=current_user.id,
        title=file_name,
        source_type="video",
        processing_status="pending"
    )

    db.add(video)
    db.commit()
    db.refresh(video)

    return {
        "message": "Video uploaded successfully",
        "document_id": video.id,
        "filename": video.filename,
        "status": video.processing_status
    }
    
from app.schemas.video import VideoUrlRequest


@router.post("/from-url")
def add_video_from_url(
    data: VideoUrlRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    print(f"{data}")
    video_url = str(data.url)
    video_title = str(data.title)
    print("Received video URL:", video_url)

    video = Document(
        filename="video-from-url",
        file_path="",
        file_type="video/url",
        file_size=0,
        owner_id=current_user.id,
        title=video_title or "Video from URL",
        source_type="video_url",
        source_url=video_url,
        processing_status="pending"
    )

    db.add(video)
    db.commit()
    db.refresh(video)

    return {
        "message": "Video URL added successfully",
        "document_id": video.id,
        "source_url": video.source_url,
        "status": video.processing_status
    }

@router.get("/")
def get_videos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    videos = (
        db.query(Document)
        .filter(
            Document.owner_id == current_user.id,
            Document.source_type.in_(["video", "video_url"])
        )
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": video.id,
            "title": video.title or video.filename,
            "filename": video.filename,
            "source_type": video.source_type,
            "status": video.processing_status,
            "duration": video.duration,
            "created_at": (
                video.created_at.isoformat()
                if video.created_at else None
            )
        }
        for video in videos
    ]
    
@router.get("/status/{video_id}")
def get_video_status(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    video = db.query(Document).filter(
        Document.id == video_id,
        Document.owner_id == current_user.id,
        Document.source_type.in_(["video", "video_url"]),
    ).first()

    if not video:
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )

    return {
        "video_id": video.id,
        "title": video.title,
        "processing_status": video.processing_status,
        "transcript_saved": video.transcript is not None,
        "segments_saved": video.transcript_segments is not None,
        "total_segments": len(video.transcript_segments or []),
    }
    
@router.get("/{video_id}/transcript")
def get_video_transcript(
    video_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    video = db.query(Document).filter(
        Document.id == video_id,
        Document.owner_id == current_user.id,
        Document.source_type.in_(["video", "video_url"])
    ).first()

    if not video:
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )

    if video.processing_status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Video processing is not completed"
        )

    return {
        "document_id": video.id,
        "transcript": video.transcript
    }
    

@router.post("/{video_id}/process")
def process_video(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Find video belonging to logged-in user
    video = (
        db.query(Document)
        .filter(
            Document.id == video_id,
            Document.owner_id == current_user.id,
            Document.source_type.in_(["video", "video_url"]),
        )
        .first()
    )

    if not video:
        raise HTTPException(
            status_code=404,
            detail="Video not found",
        )

    audio_path = None

    try:
        # 2. Update processing status
        video.processing_status = "processing"
        db.commit()
        
        # 3. Extract or download audio
        if video.source_type == "video_url":
            result = download_video_audio(video.source_url)
            print(f"result {result["audio_path"]}")
            audio_path = result["audio_path"]

            video.title = result.get("title") or video.title
            video.duration = result.get("duration")

        else:
            audio_path = extract_audio_from_video(video.file_path)

        print(f"audio path {audio_path}")
        
        # 4. Transcribe audio
        transcription = transcribe_audio(audio_path)
        print(f"trans {transcription}")
        
        if transcription["transcript"] != "" :
            video.transcript = transcription["transcript"]
            video.duration = transcription["duration"]
            print("STEP 1: Transcription completed")
            print("Transcript length:", len(transcription["transcript"]))
            print("Number of segments:", len(transcription["segments"]))

            print("STEP 2: Starting chunk preparation")
            # 5. Prepare timestamped chunks and embeddings
            prepared_chunks = prepare_video_chunks(
                transcription["segments"]
            )
            print("STEP 3: Chunk preparation completed")
            print("Number of chunks:", len(prepared_chunks))
            if not prepared_chunks:
                raise ValueError("No transcript chunks generated")

            # 6. Remove old chunks if processing again
            db.query(DocumentChunk).filter(
                DocumentChunk.document_id == video.id
            ).delete(synchronize_session=False)

            # 7. Save new chunks
            records = [
                DocumentChunk(
                    document_id=video.id,
                    content=item["content"],
                    embedding=item["embedding"],
                    start_time=item["start_time"],
                    end_time=item["end_time"],
                )
                for item in prepared_chunks
            ]

            db.add_all(records)

            # 8. Mark processing as completed
            video.processing_status = "completed"

            db.commit()

            return {
                "message": "Video processed successfully",
                "video_id": video.id,
                "title": video.title,
                "duration": video.duration,
                "total_chunks": len(records),
                "transcript_length": len(video.transcript),
            }
        raise NoAudioFoundError(
                "No speech detected in this video. "
                "It may contain music or other non-speech audio."
            )
    except NoAudioFoundError as error:
        db.rollback()

        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == current_user.id,
        ).first()

        if video:
            video.processing_status = "failed"
            db.commit()

        raise HTTPException(
            status_code=422,
            detail=str(error),
        )
    except Exception as error:
        db.rollback()

        # Print complete exception details in terminal
        print("\n========== VIDEO PROCESSING ERROR ==========")
        traceback.print_exc()
        print("============================================\n")

        # Mark the video as failed
        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == current_user.id,
        ).first()

        if video:
            video.processing_status = "failed"
            db.commit()

        raise HTTPException(
            status_code=500,
            detail=f"Video processing failed: {str(error)}",
        )

    finally:
        # 9. Clean up temporary audio
        if audio_path:
            from pathlib import Path

            ##Path(audio_path).unlink(missing_ok=True)
     
def process_video_transcription(video_id: int, owner_id: int):

    db = SessionLocal()
    audio_path = None

    try:
        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == owner_id,
            Document.source_type.in_(["video", "video_url"]),
        ).first()

        if not video:
            return

        # 1. Download or extract audio
        if video.source_type == "video_url":
            result = download_video_audio(video.source_url)
            audio_path = result["audio_path"]

            video.title = result.get("title") or video.title
            video.duration = result.get("duration")

        else:
            audio_path = extract_audio_from_video(video.file_path)

        # 2. Transcribe audio
        transcription = transcribe_audio(audio_path)

        if not transcription["transcript"].strip():
            raise NoAudioFoundError(
                "No speech detected in this video."
            )

        # 3. Save transcript and timestamped segments
        video.transcript = transcription["transcript"]

        video.transcript_segments = transcription["segments"]

        video.duration = transcription["duration"]

        video.processing_status = "transcribed"

        db.commit()

        print(f"Video {video_id} transcription completed.")
        print(f"Total segments: {len(video.transcript_segments)}")

    except NoAudioFoundError as error:

        db.rollback()

        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == owner_id
        ).first()

        if video:
            video.processing_status = "failed"
            db.commit()

        print(f"Video transcription failed: {error}")

    except Exception as error:

        db.rollback()
        traceback.print_exc()

        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == owner_id
        ).first()

        if video:
            video.processing_status = "failed"
            db.commit()

        print(f"Transcription error: {error}")

    finally:

        if audio_path:
            Path(audio_path).unlink(missing_ok=True)

        db.close()       

@router.post("/{video_id}/transcribe")
def transcribe_video(
    video_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    video = db.query(Document).filter(
        Document.id == video_id,
        Document.owner_id == current_user.id,
        Document.source_type.in_(["video", "video_url"]),
    ).first()

    if not video:
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )

    if video.processing_status in ["transcribing", "indexing"]:
        raise HTTPException(
            status_code=409,
            detail="Video is already being processed."
        )

    # Update status before starting background task
    video.processing_status = "transcribing"
    db.commit()

    background_tasks.add_task(
        process_video_transcription,
        video_id,
        current_user.id
    )

    return {
        "message": "Video transcription started.",
        "video_id": video_id,
        "processing_status": "transcribing"
    }
 
    

@router.post("/{video_id}/index")
def index_video(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    video = db.query(Document).filter(
        Document.id == video_id,
        Document.owner_id == current_user.id,
        Document.source_type.in_(["video", "video_url"]),
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if not video.transcript_segments:
        raise HTTPException(
            status_code=400,
            detail="Please transcribe the video before indexing.",
        )

    try:
        video.processing_status = "indexing"
        db.commit()

        # 1. Prepare timestamped chunks and embeddings
        prepared_chunks = prepare_video_chunks(
            video.transcript_segments
        )

        if not prepared_chunks:
            raise ValueError("No transcript chunks generated")

        # 2. Remove old chunks if re-indexing
        db.query(DocumentChunk).filter(
            DocumentChunk.document_id == video.id
        ).delete(synchronize_session=False)

        # 3. Save new chunks
        records = [
            DocumentChunk(
                document_id=video.id,
                content=item["content"],
                embedding=item["embedding"],
                start_time=item["start_time"],
                end_time=item["end_time"],
            )
            for item in prepared_chunks
        ]

        db.add_all(records)

        # 4. Mark completed
        video.processing_status = "completed"
        db.commit()

        return {
            "message": "Video indexing completed",
            "video_id": video.id,
            "total_chunks": len(records),
            "processing_status": video.processing_status,
        }

    except Exception as error:
        db.rollback()
        traceback.print_exc()

        video = db.query(Document).filter(
            Document.id == video_id,
            Document.owner_id == current_user.id,
        ).first()

        if video:
            video.processing_status = "failed"
            db.commit()

        raise HTTPException(
            status_code=500,
            detail=f"Video indexing failed: {str(error)}",
        )


class NoAudioFoundError(Exception):
    pass


