from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Over(Base):
    __tablename__ = "overs"

    __table_args__ = (
        UniqueConstraint(
            "innings_id",
            "over_number",
            name="uq_over_innings_number"
        ),
        CheckConstraint(
            "over_number >= 1",
            name="ck_over_number"
        ),
        CheckConstraint(
            "legal_balls BETWEEN 0 AND 6 "
            "AND total_runs >= 0 "
            "AND wickets >= 0",
            name="ck_over_score"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    innings_id: Mapped[int] = mapped_column(
        ForeignKey("innings.id"),
        nullable=False
    )

    over_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    bowler_id: Mapped[int | None] = mapped_column(
        ForeignKey("players.id"),
        nullable=True
    )

    total_runs: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    legal_balls: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    wickets: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    predictions_locked: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    is_completed: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    predictions_scored: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )