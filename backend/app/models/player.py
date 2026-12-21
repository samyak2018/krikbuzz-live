from sqlalchemy import (
    String,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Player(Base):
    __tablename__ = "players"

    __table_args__ = (
        CheckConstraint(
            "role IN ('batter', 'bowler', "
            "'all_rounder', 'wicketkeeper')",
            name="ck_players_role"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    batting_style: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )

    bowling_style: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )