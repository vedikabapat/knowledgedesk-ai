
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from sqlalchemy import Column, JSON


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    file_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    file_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    owner = relationship("User", backref="documents")

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )
    
    source_type: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        default="document"
    )
    
    source_url: Mapped[str] = mapped_column(
        String,
        nullable=True
    )
    
    duration: Mapped[str] = mapped_column(
        Integer,
        nullable=False
    )
    
    processing_status: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        default="pending"
    )
    
    transcript: Mapped[str] = mapped_column(
        String,
        nullable=True
    )
    
    transcript_segments = mapped_column(JSON, nullable=True)