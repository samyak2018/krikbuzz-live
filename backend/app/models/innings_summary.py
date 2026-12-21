from datetime import datetime

from sqlalchemy import (
    BigInteger,
    String,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InningsSummary(Base):
    __tablename__ = "innings_summaries"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'generated', 'failed')",
            name="ck_summary_status"
        ),
        CheckConstraint(
            "CASE WHEN status = 'generated' THEN "
            "CASE WHEN jsonb_typeof(highlights) = 'array' "
            "THEN jsonb_array_length(highlights) = 3 "
            "ELSE false END ELSE true END",
            name="ck_summary_highlights"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    innings_id: Mapped[int] = mapped_column(
        ForeignKey("innings.id"),
        unique=True,
        nullable=False
    )

    highlights: Mapped[list | None] = mapped_column(
        JSONB, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), server_default="pending"
    )

    model_name: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    generated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )