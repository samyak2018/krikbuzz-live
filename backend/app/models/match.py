from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
    text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Match(Base):
    __tablename__ = "matches"

    __table_args__ = (
        CheckConstraint(
            "status IN ('scheduled', 'live', 'completed')",
            name="ck_matches_status"
        ),
        CheckConstraint(
            "team_a_id <> team_b_id",
            name="ck_matches_different_teams"
        ),
        CheckConstraint(
            "last_seq >= 0",
            name="ck_matches_last_seq"
        ),
        CheckConstraint(
            "cycle_number >= 1",
            name="ck_matches_cycle"
        ),
        CheckConstraint(
            "overs_per_innings > 0",
            name="ck_matches_overs"
        ),
    )

    id: Mapped[str] = mapped_column(
        String(50), primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    team_a_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"),
        nullable=False
    )

    team_b_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"),
        nullable=False
    )

    venue: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )

    match_format: Mapped[str] = mapped_column(
        String(20),
        default="T20",
        server_default="T20",
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="scheduled",
        server_default="scheduled",
        nullable=False
    )

    overs_per_innings: Mapped[int] = mapped_column(
        Integer,
        default=20,
        server_default=text("20"),
        nullable=False
    )

    last_seq: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        server_default=text("0"),
        nullable=False
    )

    cycle_number: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default=text("1"),
        nullable=False
    )

    is_demo: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )