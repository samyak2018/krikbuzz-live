from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    ForeignKey,
    Boolean,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Innings(Base):
    __tablename__ = "innings"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "cycle_number",
            "innings_number",
            name="uq_innings_match_cycle_number"
        ),
        CheckConstraint(
            "innings_number IN (1, 2)",
            name="ck_innings_number"
        ),
        CheckConstraint(
            "batting_team_id <> bowling_team_id",
            name="ck_innings_teams"
        ),
        CheckConstraint(
            "total_runs >= 0 AND wickets BETWEEN 0 AND 10 "
            "AND legal_balls >= 0 AND extras >= 0 "
            "AND extras <= total_runs",
            name="ck_innings_score"
        ),
        CheckConstraint(
            "cycle_number >= 1",
            name="ck_innings_cycle"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False
    )

    cycle_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    innings_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    batting_team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"), nullable=False
    )

    bowling_team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id"), nullable=False
    )

    total_runs: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    wickets: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    legal_balls: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    extras: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    target_runs: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    striker_id: Mapped[int | None] = mapped_column(
        ForeignKey("players.id"), nullable=True
    )

    non_striker_id: Mapped[int | None] = mapped_column(
        ForeignKey("players.id"), nullable=True
    )

    bowler_id: Mapped[int | None] = mapped_column(
        ForeignKey("players.id"), nullable=True
    )

    is_completed: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )