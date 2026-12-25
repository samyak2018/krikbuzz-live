from sqlalchemy import select, text
from sqlalchemy.orm import aliased

from app.db.session import AsyncSessionLocal

from app.models.match import Match
from app.models.innings import Innings
from app.models.team import Team

from app.services.cricket_engine import (
    format_overs,
    calculate_run_rate,
)

from app.services.statistics_service import (
    get_batting_statistics,
    get_bowling_statistics,
    get_recent_deliveries,
    build_chase_analysis,
)


# =====================================================
# COMPLETED INNINGS STATISTICS
# =====================================================

async def get_completed_innings_statistics(
    match_id: str,
    cycle: int,
    innings_number: int,
) -> dict | None:

    batting_team = aliased(Team)
    bowling_team = aliased(Team)

    async with AsyncSessionLocal() as db:

        # Ensure all statistics use the same
        # consistent database snapshot.

        await db.execute(
            text(
                "SET TRANSACTION ISOLATION LEVEL "
                "REPEATABLE READ, READ ONLY"
            )
        )

        result = await db.execute(
            select(
                Innings,
                Match,
                batting_team.name.label(
                    "batting_team_name"
                ),
                bowling_team.name.label(
                    "bowling_team_name"
                ),
            )
            .join(
                Match,
                Match.id == Innings.match_id,
            )
            .join(
                batting_team,
                batting_team.id
                == Innings.batting_team_id,
            )
            .join(
                bowling_team,
                bowling_team.id
                == Innings.bowling_team_id,
            )
            .where(
                Innings.match_id == match_id,
                Innings.cycle_number == cycle,
                Innings.innings_number == innings_number,
                Innings.is_completed.is_(True),
            )
        )

        row = result.one_or_none()

        if row is None:
            return None

        (
            innings,
            match,
            batting_team_name,
            bowling_team_name,
        ) = row

        batting_statistics = await get_batting_statistics(
            db,
            innings.id,
        )

        bowling_statistics = await get_bowling_statistics(
            db,
            innings.id,
        )

        recent_deliveries = await get_recent_deliveries(
            db,
            innings.id,
        )

        return {
            "inningsId": innings.id,
            "matchId": match.id,
            "title": match.title,
            "format": match.match_format,
            "cycle": innings.cycle_number,
            "innings": innings.innings_number,

            "battingTeam": batting_team_name,
            "bowlingTeam": bowling_team_name,

            "totalRuns": innings.total_runs,
            "wickets": innings.wickets,
            "legalBalls": innings.legal_balls,
            "extras": innings.extras,

            "overs": format_overs(
                innings.legal_balls
            ),

            "runRate": calculate_run_rate(
                innings.total_runs,
                innings.legal_balls,
            ),

            "target": innings.target_runs,

            "isCompleted": innings.is_completed,

            "battingStatistics": batting_statistics,

            "bowlingStatistics": bowling_statistics,

            "recentDeliveries": recent_deliveries,

            "chase": build_chase_analysis(
                innings,
                match.overs_per_innings,
            ),
        }