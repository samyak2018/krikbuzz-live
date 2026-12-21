import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Text,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    __table_args__ = (
        CheckConstraint(
            "char_length(trim(text)) BETWEEN 1 AND 500",
            name="ck_chat_message_length"
        ),
        CheckConstraint(
            "moderation_status IN "
            "('pending', 'approved', 'blocked', 'failed')",
            name="ck_chat_moderation_status"
        ),
        Index(
            "ix_chat_match_created",
            "match_id",
            "created_at"
        ),
        Index(
            "ix_chat_user_created",
            "user_id",
            "created_at"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    text: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    moderation_status: Mapped[str] = mapped_column(
        String(20), server_default="pending"
    )

    moderation_reason: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )