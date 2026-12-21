import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    Index,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "over_id",
            name="uq_prediction_user_over"
        ),
        CheckConstraint(
            "bucket IN ('0-5', '6-10', '11+')",
            name="ck_prediction_bucket"
        ),
        CheckConstraint(
            "actual_bucket IN ('0-5', '6-10', '11+')",
            name="ck_prediction_actual_bucket"
        ),
        CheckConstraint(
            "points IN (0, 3, 10)",
            name="ck_prediction_points"
        ),
        CheckConstraint(
            "status IN ('pending', 'scored', 'cancelled')",
            name="ck_prediction_status"
        ),
        CheckConstraint(
            "(status = 'scored' AND points IS NOT NULL "
            "AND actual_bucket IS NOT NULL "
            "AND scored_at IS NOT NULL) OR "
            "(status <> 'scored' AND points IS NULL "
            "AND actual_bucket IS NULL "
            "AND scored_at IS NULL)",
            name="ck_prediction_scoring_state"
        ),
        Index(
            "ix_predictions_match_user",
            "match_id",
            "user_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False
    )

    over_id: Mapped[int] = mapped_column(
        ForeignKey("overs.id"),
        nullable=False,
        index=True
    )

    bucket: Mapped[str] = mapped_column(
        String(10), nullable=False
    )

    actual_bucket: Mapped[str | None] = mapped_column(
        String(10), nullable=True
    )

    points: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), server_default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    scored_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )