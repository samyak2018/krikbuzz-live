from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Boolean,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Ball(Base):
    __tablename__ = "balls"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "seq",
            name="uq_ball_match_seq"
        ),
        UniqueConstraint(
            "over_id",
            "delivery_number",
            name="uq_ball_over_delivery"
        ),
        CheckConstraint(
            "seq > 0 AND delivery_number > 0",
            name="ck_ball_sequence"
        ),
        CheckConstraint(
            "runs_batter >= 0 AND runs_extras >= 0 "
            "AND runs_total = runs_batter + runs_extras",
            name="ck_ball_runs"
        ),
        CheckConstraint(
            "extra_type IN "
            "('none', 'wide', 'no_ball', 'bye', 'leg_bye')",
            name="ck_ball_extra_type"
        ),
        CheckConstraint(
            "is_legal = "
            "(extra_type NOT IN ('wide', 'no_ball'))",
            name="ck_ball_legal_delivery"
        ),
        CheckConstraint(
            "commentary_status IN "
            "('pending', 'generated', 'fallback','failed')",
            name="ck_ball_commentary_status"
        ),
        CheckConstraint(
            "(is_wicket AND dismissed_player_id IS NOT NULL "
            "AND wicket_type IS NOT NULL) OR "
            "(NOT is_wicket AND dismissed_player_id IS NULL "
            "AND wicket_type IS NULL)",
            name="ck_ball_wicket"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    match_id: Mapped[str] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False
    )

    innings_id: Mapped[int] = mapped_column(
        ForeignKey("innings.id"),
        nullable=False,
        index=True
    )

    over_id: Mapped[int] = mapped_column(
        ForeignKey("overs.id"),
        nullable=False
    )

    seq: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )

    delivery_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    batter_id: Mapped[int] = mapped_column(
        ForeignKey("players.id"),
        nullable=False
    )

    non_striker_id: Mapped[int] = mapped_column(
        ForeignKey("players.id"),
        nullable=False
    )

    bowler_id: Mapped[int] = mapped_column(
        ForeignKey("players.id"),
        nullable=False
    )

    runs_batter: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    runs_extras: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    runs_total: Mapped[int] = mapped_column(
        Integer, server_default=text("0")
    )

    extra_type: Mapped[str] = mapped_column(
        String(20), server_default="none"
    )

    is_legal: Mapped[bool] = mapped_column(
        Boolean, server_default=text("true")
    )

    is_wicket: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    wicket_type: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    dismissed_player_id: Mapped[int | None] = mapped_column(
        ForeignKey("players.id"),
        nullable=True
    )

    is_bowler_wicket: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false")
    )

    score_snapshot: Mapped[dict] = mapped_column(
        JSONB, nullable=False
    )

    commentary: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    commentary_status: Mapped[str] = mapped_column(
        String(20), server_default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )