from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.models.ball import Ball
from app.models.innings import Innings
from app.models.match import Match
from app.models.player import Player
from app.models.team import Team
from app.models.over import Over

from app.services.cricket_engine import (
    format_overs,
    calculate_run_rate,
)

# =====================================================
# SAFE CALCULATIONS
# =====================================================

def safe_rate(
    numerator: int,
    denominator: int,
    multiplier: int = 1,
) -> float | None:

    if denominator <= 0:
        return None

    return round(
        numerator * multiplier / denominator,
        2,
    )

# =====================================================
# BATTING STATISTICS
# =====================================================

async def get_batting_statistics(
    db: AsyncSession,
    innings_id: int,
) -> list[dict]:

    query = (
        select(
            Player.id.label("player_id"),
            Player.name.label("player_name"),

            func.sum(
                Ball.runs_batter
            ).label("runs"),

            func.count(Ball.id).filter(
                Ball.extra_type != "wide"
            ).label("balls_faced"),

            func.count(Ball.id).filter(
                Ball.runs_batter == 4
            ).label("fours"),

            func.count(Ball.id).filter(
                Ball.runs_batter == 6
            ).label("sixes"),
        )
        .join(
            Player,
            Player.id == Ball.batter_id,
        )
        .where(
            Ball.innings_id == innings_id
        )
        .group_by(
            Player.id,
            Player.name,
        )
        .order_by(
            func.sum(Ball.runs_batter).desc(),
            Player.id.asc(),
        )
    )

    result = await db.execute(query)

    statistics = []

    for row in result.all():

        statistics.append({
            "playerId": row.player_id,
            "playerName": row.player_name,
            "runs": row.runs,
            "ballsFaced": row.balls_faced,
            "fours": row.fours,
            "sixes": row.sixes,
            "strikeRate": safe_rate(
                row.runs,
                row.balls_faced,
                100,
            ),
        })

    return statistics

# =====================================================
# BOWLING STATISTICS
# =====================================================

async def get_bowling_statistics(
    db: AsyncSession,
    innings_id: int,
) -> list[dict]:

    charged_runs = (
        Ball.runs_batter
        + case(
            (
                Ball.extra_type.in_(
                    ["wide", "no_ball"]
                ),
                Ball.runs_extras,
            ),
            else_=0,
        )
    )

    query = (
        select(
            Player.id.label("player_id"),
            Player.name.label("player_name"),

            func.count(Ball.id).filter(
                Ball.is_legal.is_(True)
            ).label("legal_balls"),

            func.sum(
                charged_runs
            ).label("runs_conceded"),

            func.count(Ball.id).filter(
                Ball.is_bowler_wicket.is_(True)
            ).label("wickets"),

            func.count(Ball.id).filter(
                Ball.extra_type == "wide"
            ).label("wides"),

            func.count(Ball.id).filter(
                Ball.extra_type == "no_ball"
            ).label("no_balls"),
        )
        .join(
            Player,
            Player.id == Ball.bowler_id,
        )
        .where(
            Ball.innings_id == innings_id
        )
        .group_by(
            Player.id,
            Player.name,
        )
        .order_by(
            func.count(Ball.id).filter(
                Ball.is_bowler_wicket.is_(True)
            ).desc(),
            func.sum(charged_runs).asc(),
            Player.id.asc(),
        )
    )

    result = await db.execute(query)

    statistics = []

    for row in result.all():

        statistics.append({
            "playerId": row.player_id,
            "playerName": row.player_name,
            "legalBalls": row.legal_balls,
            "overs": format_overs(
                row.legal_balls
            ),
            "runsConceded": row.runs_conceded,
            "wickets": row.wickets,
            "wideDeliveries": row.wides,
            "noBallDeliveries": row.no_balls,
            "economy": safe_rate(
                row.runs_conceded,
                row.legal_balls,
                6,
            ),
        })

    return statistics

# =====================================================
# RECENT DELIVERIES
# =====================================================

async def get_recent_deliveries(
    db: AsyncSession,
    innings_id: int,
    limit: int = 6,
) -> list[dict]:

    batter = aliased(Player)
    bowler = aliased(Player)

    query = (
        select(
            Ball,
            batter.name.label("batter_name"),
            bowler.name.label("bowler_name"),
            Over.over_number,
        )
        .join(
            batter,
            batter.id == Ball.batter_id,
        )
        .join(
            bowler,
            bowler.id == Ball.bowler_id,
        )
        .join(
            Over,
            Over.id == Ball.over_id,
        )
        .where(
            Ball.innings_id == innings_id
        )
        .order_by(Ball.seq.desc())
        .limit(limit)
    )

    result = await db.execute(query)

    deliveries = []

    for ball, batter_name, bowler_name, over_number in (
        reversed(result.all())
    ):

        deliveries.append({
            "seq": ball.seq,
            "over": over_number,
            "delivery": ball.delivery_number,
            "batter": batter_name,
            "bowler": bowler_name,
            "runs": ball.runs_total,
            "batterRuns": ball.runs_batter,
            "extras": ball.runs_extras,
            "extraType": ball.extra_type,
            "isLegal": ball.is_legal,
            "isWicket": ball.is_wicket,
            "wicketType": ball.wicket_type,
        })

    return deliveries

# =====================================================
# CHASE ANALYSIS
# =====================================================

def build_chase_analysis(
    innings: Innings,
    overs_per_innings: int,
) -> dict | None:

    if innings.target_runs is None:
        return None

    remaining_runs = max(
        0,
        innings.target_runs - innings.total_runs,
    )

    remaining_balls = max(
        0,
        overs_per_innings * 6
        - innings.legal_balls,
    )

    remaining_wickets = max(
        0,
        10 - innings.wickets,
    )

    required_rate = None

    if remaining_runs == 0:

        required_rate = 0.0

    elif (
        not innings.is_completed
        and remaining_balls > 0
        and remaining_wickets > 0
    ):

        required_rate = safe_rate(
            remaining_runs,
            remaining_balls,
            6,
        )

    return {
        "target": innings.target_runs,
        "runsRequired": remaining_runs,
        "ballsRemaining": remaining_balls,
        "wicketsRemaining": remaining_wickets,
        "requiredRunRate": required_rate,
        "targetAchieved": remaining_runs == 0,
        "inningsCompleted": innings.is_completed,
    }

# =====================================================
# COMPLETE MATCH CONTEXT
# =====================================================

async def get_match_statistics(
    db: AsyncSession,
    match_id: str,
) -> dict | None:

    # Keep all statistics in one consistent PostgreSQL
    # snapshot, even while new balls are being generated.
    # Call this function with a fresh database session.

    from sqlalchemy import text

    await db.execute(
        text(
            "SET TRANSACTION ISOLATION LEVEL "
            "REPEATABLE READ, READ ONLY"
        )
    )

    team_a = aliased(Team)
    team_b = aliased(Team)

    match_query = (
        select(
            Match,
            team_a.name.label("team_a_name"),
            team_b.name.label("team_b_name"),
        )
        .join(
            team_a,
            team_a.id == Match.team_a_id,
        )
        .join(
            team_b,
            team_b.id == Match.team_b_id,
        )
        .where(
            Match.id == match_id
        )
    )

    result = await db.execute(match_query)

    row = result.one_or_none()

    if row is None:
        return None

    match, team_a_name, team_b_name = row

    team_names = {
        match.team_a_id: team_a_name,
        match.team_b_id: team_b_name,
    }

    innings_query = (
        select(Innings)
        .where(
            Innings.match_id == match_id,
            Innings.cycle_number == match.cycle_number,
        )
        .order_by(
            Innings.innings_number.asc()
        )
    )

    result = await db.execute(innings_query)

    innings_list = result.scalars().all()

    innings_statistics = []

    for innings in innings_list:

        batting = await get_batting_statistics(
            db,
            innings.id,
        )

        bowling = await get_bowling_statistics(
            db,
            innings.id,
        )

        recent_deliveries = (
            await get_recent_deliveries(
                db,
                innings.id,
            )
        )

        innings_statistics.append({
            "innings": innings.innings_number,

            "battingTeam": team_names[
                innings.batting_team_id
            ],

            "bowlingTeam": team_names[
                innings.bowling_team_id
            ],

            "totalRuns": innings.total_runs,
            "wickets": innings.wickets,
            "legalBalls": innings.legal_balls,

            "overs": format_overs(
                innings.legal_balls
            ),

            "extras": innings.extras,

            "runRate": calculate_run_rate(
                innings.total_runs,
                innings.legal_balls,
            ),

            "isCompleted": innings.is_completed,

            "battingStatistics": batting,
            "bowlingStatistics": bowling,
            "recentDeliveries": recent_deliveries,

            "chase": build_chase_analysis(
                innings,
                match.overs_per_innings,
            ),
        })

    return {
        "matchId": match.id,
        "title": match.title,
        "venue": match.venue,
        "format": match.match_format,
        "status": match.status,
        "cycle": match.cycle_number,
        "lastSeq": match.last_seq,
        "oversPerInnings": match.overs_per_innings,
        "teamA": team_a_name,
        "teamB": team_b_name,

        "currentInnings": (
            innings_statistics[-1]["innings"]
            if innings_statistics
            else None
        ),

        "innings": innings_statistics,
    }