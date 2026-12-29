
from datetime import datetime

from sqlalchemy.orm import relationship

from sqlalchemy import (
    Integer,
    Text,
    DateTime,
    ForeignKey,
    func,
    Float
)
from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector

from app.core.database import Base


class DocumentChunk(Base):
    
    document = relationship("Document")
    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    embedding = mapped_column(
        Vector(384),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    page_number: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )
    start_time: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    end_time: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )