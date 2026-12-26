
import random
from datetime import datetime, timezone

from sqlalchemy import select, func

from app.db.session import AsyncSessionLocal
from app.models.match import Match
from app.models.player import Player
from app.models.match_player import MatchPlayer
from app.models.innings import Innings
from app.models.over import Over
from app.models.ball import Ball

from app.services.prediction_service import (
    score_over_predictions,
    cancel_unplayed_predictions,
)

from app.core.config import settings

from app.services.commentary_service import (
    fallback_commentary,
    should_generate_ai_commentary,
)


def utc_now():
    return datetime.now(timezone.utc)


def format_overs(legal_balls: int) -> str:
    return f"{legal_balls // 6}.{legal_balls % 6}"


def calculate_run_rate(runs: int, legal_balls: int) -> float:
    if legal_balls == 0:
        return 0.0

    return round(runs * 6 / legal_balls, 2)


def generate_outcome(free_hit=False):
    outcome = random.choices(
        population=[
            "0", "1", "2", "3", "4",
            "6", "W", "WD", "NB"
        ],
        weights=[
            27, 30, 12, 2, 14,
            6, 5, 3, 1
        ],
        k=1,
    )[0]

    # Ordinary bowler wickets are not allowed on a free hit.
    if free_hit and outcome == "W":
        outcome = "0"

    if outcome == "WD":
        return {
            "runs_batter": 0,
            "runs_extras": 1,
            "extra_type": "wide",
            "is_legal": False,
            "is_wicket": False,
        }

    if outcome == "NB":
        return {
            "runs_batter": 0,
            "runs_extras": 1,
            "extra_type": "no_ball",
            "is_legal": False,
            "is_wicket": False,
        }

    if outcome == "W":
        return {
            "runs_batter": 0,
            "runs_extras": 0,
            "extra_type": "none",
            "is_legal": True,
            "is_wicket": True,
        }

    return {
        "runs_batter": int(outcome),
        "runs_extras": 0,
        "extra_type": "none",
        "is_legal": True,
        "is_wicket": False,
    }


# =====================================================
# TEAM PLAYERS
# =====================================================

async def get_team_players(db, match_id, team_id):
    result = await db.execute(
        select(Player)
        .join(
            MatchPlayer,
            MatchPlayer.player_id == Player.id,
        )
        .where(
            MatchPlayer.match_id == match_id,
            MatchPlayer.is_playing.is_(True),
            Player.team_id == team_id,
        )
        .order_by(Player.id)
    )

    return list(result.scalars().all())


# =====================================================
# OPTIMIZED BOWLER SELECTION
# =====================================================

async def choose_bowler(
    db, match_id, innings, previous_bowler=None
):
    usage = (
        select(
            Over.bowler_id.label("bowler_id"),
            func.count(Over.id).label("overs_used"),
        )
        .where(Over.innings_id == innings.id)
        .group_by(Over.bowler_id)
        .subquery()
    )

    overs_used = func.coalesce(
        usage.c.overs_used, 0
    )

    query = (
        select(Player.id)
        .join(
            MatchPlayer,
            MatchPlayer.player_id == Player.id,
        )
        .outerjoin(
            usage,
            usage.c.bowler_id == Player.id,
        )
        .where(
            MatchPlayer.match_id == match_id,
            MatchPlayer.is_playing.is_(True),
            Player.team_id == innings.bowling_team_id,
            Player.role.in_(["bowler", "all_rounder"]),
            overs_used < 4,
        )
    )

    if previous_bowler is not None:
        query = query.where(
            Player.id != previous_bowler
        )

    query = query.order_by(
        overs_used,
        Player.id,
    ).limit(1)

    result = await db.execute(query)
    bowler_id = result.scalar_one_or_none()

    if bowler_id is None:
        raise RuntimeError(
            "No eligible bowler available"
        )

    return bowler_id


# =====================================================
# CREATE INNINGS
# =====================================================

async def create_innings(
    db,
    match,
    innings_number,
    batting_team_id,
    bowling_team_id,
    target_runs=None,
):
    batters = await get_team_players(
        db, match.id, batting_team_id
    )

    innings = Innings(
        match_id=match.id,
        cycle_number=match.cycle_number,
        innings_number=innings_number,
        batting_team_id=batting_team_id,
        bowling_team_id=bowling_team_id,
        total_runs=0,
        wickets=0,
        legal_balls=0,
        extras=0,
        target_runs=target_runs,
        striker_id=batters[0].id,
        non_striker_id=batters[1].id,
        is_completed=False,
    )

    db.add(innings)
    await db.flush()

    innings.bowler_id = await choose_bowler(
        db, match.id, innings
    )

    return innings


# =====================================================
# ACTIVE INNINGS
# =====================================================

async def get_active_innings(db, match):
    result = await db.execute(
        select(Innings)
        .where(
            Innings.match_id == match.id,
            Innings.cycle_number == match.cycle_number,
            Innings.is_completed.is_(False),
        )
        .order_by(Innings.innings_number.desc())
        .limit(1)
    )

    innings = result.scalar_one_or_none()

    if innings is None:
        raise RuntimeError(
            "No active innings found"
        )

    return innings


# =====================================================
# GET OR CREATE OVER
# =====================================================

async def get_or_create_over(db, innings):
    over_number = innings.legal_balls // 6 + 1

    result = await db.execute(
        select(Over).where(
            Over.innings_id == innings.id,
            Over.over_number == over_number,
        )
    )

    over = result.scalar_one_or_none()

    if over is None:
        over = Over(
            innings_id=innings.id,
            over_number=over_number,
            bowler_id=innings.bowler_id,
            total_runs=0,
            legal_balls=0,
            wickets=0,
            predictions_locked=False,
            predictions_scored=False,
            is_completed=False,
            started_at=utc_now(),
        )

        db.add(over)
        await db.flush()

    if over.started_at is None:
        over.started_at = utc_now()

    if over.bowler_id is None:
        over.bowler_id = innings.bowler_id

    return over


# =====================================================
# NEXT BATTER
# =====================================================

async def next_batter(db, match, innings):
    result = await db.execute(
        select(Ball.dismissed_player_id)
        .where(
            Ball.innings_id == innings.id,
            Ball.is_wicket.is_(True),
        )
    )

    dismissed = set(result.scalars().all())

    players = await get_team_players(
        db,
        match.id,
        innings.batting_team_id,
    )

    unavailable = dismissed | {
        innings.striker_id,
        innings.non_striker_id,
    }

    for player in players:
        if player.id not in unavailable:
            return player.id

    return None


# =====================================================
# OPTIMIZED PREVIOUS DELIVERY QUERY
# =====================================================

async def get_previous_delivery(
    db, innings_id, over_id
):
    result = await db.execute(
        select(
            Ball.over_id,
            Ball.delivery_number,
            Ball.extra_type,
            Ball.is_legal,
            Ball.score_snapshot,
        )
        .where(Ball.innings_id == innings_id)
        .order_by(Ball.seq.desc())
        .limit(1)
    )

    previous = result.one_or_none()

    if previous is None:
        return False, 1

    free_hit = (
        previous.extra_type == "no_ball"
        or (
            not previous.is_legal
            and bool(
                previous.score_snapshot.get(
                    "freeHit", False
                )
            )
        )
    )

    delivery_number = (
        previous.delivery_number + 1
        if previous.over_id == over_id
        else 1
    )

    return free_hit, delivery_number


# =====================================================
# MAIN CRICKET SIMULATION ENGINE
# =====================================================

async def simulate_ball(match_id="demo"):
    async with AsyncSessionLocal() as db:
        async with db.begin():

            # Lock match to serialize concurrent simulations.
            result = await db.execute(
                select(Match)
                .where(Match.id == match_id)
                .with_for_update()
            )

            match = result.scalar_one_or_none()

            if match is None:
                raise ValueError("Match not found")

            if match.status != "live":
                raise ValueError("Match is not live")

            innings = await get_active_innings(
                db, match
            )

            over = await get_or_create_over(
                db, innings
            )

            # One query for free hit and delivery number.
            free_hit, delivery_number = (
                await get_previous_delivery(
                    db, innings.id, over.id
                )
            )

            outcome = generate_outcome(free_hit)

            batter_id = innings.striker_id
            non_striker_id = innings.non_striker_id
            bowler_id = innings.bowler_id

            runs_total = (
                outcome["runs_batter"]
                + outcome["runs_extras"]
            )

            # Update global sequence.
            match.last_seq += 1

            # Update innings score.
            innings.total_runs += runs_total
            innings.extras += outcome["runs_extras"]

            # Update over score.
            over.total_runs += runs_total
            over.predictions_locked = True

            if outcome["is_legal"]:
                innings.legal_balls += 1
                over.legal_balls += 1

            if outcome["is_wicket"]:
                innings.wickets += 1
                over.wickets += 1

            # Check innings completion.
            innings_finished = (
                innings.wickets >= 10
                or innings.legal_balls
                >= match.overs_per_innings * 6
                or (
                    innings.target_runs is not None
                    and innings.total_runs
                    >= innings.target_runs
                )
            )

            over_finished = over.legal_balls == 6

            # Build WebSocket-compatible ball snapshot.
            snapshot = {
                "type": "ball",
                "matchId": match.id,
                "seq": match.last_seq,
                "cycle": match.cycle_number,
                "innings": innings.innings_number,
                "over": over.over_number,
                "delivery": delivery_number,
                "batterId": batter_id,
                "nonStrikerId": non_striker_id,
                "bowlerId": bowler_id,
                "runs": runs_total,
                "runsBatter": outcome["runs_batter"],
                "runsExtras": outcome["runs_extras"],
                "extraType": outcome["extra_type"],
                "isLegal": outcome["is_legal"],
                "isWicket": outcome["is_wicket"],
                "freeHit": free_hit,
                "totalRuns": innings.total_runs,
                "wickets": innings.wickets,
                "legalBalls": innings.legal_balls,
                "overs": format_overs(
                    innings.legal_balls
                ),
                "runRate": calculate_run_rate(
                    innings.total_runs,
                    innings.legal_balls,
                ),
                "target": innings.target_runs,
                "battingTeamId": innings.batting_team_id,
                "bowlingTeamId": innings.bowling_team_id,
                "overCompleted": over_finished,
                "inningsCompleted": innings_finished,
                "matchCompleted": (
                    innings_finished
                    and innings.innings_number == 2
                ),
                "timestamp": utc_now().isoformat(),
            }

            # =====================================================
            # IMMEDIATE FACTUAL COMMENTARY
            # =====================================================

            commentary = fallback_commentary(snapshot)

            requires_ai = (
                settings.AI_COMMENTARY_ENABLED
                and should_generate_ai_commentary(snapshot)
            )

            commentary_status = (
                "pending" if requires_ai else "fallback"
            )

            snapshot["commentary"] = commentary
            snapshot["commentaryStatus"] = commentary_status

            # =====================================================
            # PERSIST BALL
            # =====================================================

            ball = Ball(
                match_id=match.id,
                innings_id=innings.id,
                over_id=over.id,
                seq=match.last_seq,
                delivery_number=delivery_number,
                batter_id=batter_id,
                non_striker_id=non_striker_id,
                bowler_id=bowler_id,
                runs_batter=outcome["runs_batter"],
                runs_extras=outcome["runs_extras"],
                runs_total=runs_total,
                extra_type=outcome["extra_type"],
                is_legal=outcome["is_legal"],
                is_wicket=outcome["is_wicket"],
                wicket_type=(
                    "bowled"
                    if outcome["is_wicket"]
                    else None
                ),
                dismissed_player_id=(
                    batter_id
                    if outcome["is_wicket"]
                    else None
                ),
                is_bowler_wicket=outcome["is_wicket"],
                score_snapshot=snapshot,
                commentary=commentary,
                commentary_status=commentary_status,
            )

            db.add(ball)

            # SQLAlchemy autoflush handles pending changes
            # before ORM queries and transaction commit.

            # Handle wicket and strike rotation.
            if not innings_finished:
                if outcome["is_wicket"]:
                    innings.striker_id = await next_batter(
                        db, match, innings
                    )

                elif outcome["runs_batter"] % 2 == 1:
                    (
                        innings.striker_id,
                        innings.non_striker_id,
                    ) = (
                        innings.non_striker_id,
                        innings.striker_id,
                    )

            # Complete over and score predictions.
            if over_finished or innings_finished:
                over.is_completed = True
                over.completed_at = utc_now()

                await score_over_predictions(db, over)

            # Rotate strike and bowler after six legal balls.
            if over_finished and not innings_finished:
                (
                    innings.striker_id,
                    innings.non_striker_id,
                ) = (
                    innings.non_striker_id,
                    innings.striker_id,
                )

                innings.bowler_id = await choose_bowler(
                    db,
                    match.id,
                    innings,
                    previous_bowler=bowler_id,
                )

            # Handle innings and match completion.
            if innings_finished:
                innings.is_completed = True
                innings.completed_at = utc_now()

                await cancel_unplayed_predictions(
                    db, innings.id
                )

                # Start second innings.
                if innings.innings_number == 1:
                    await create_innings(
                        db,
                        match,
                        innings_number=2,
                        batting_team_id=innings.bowling_team_id,
                        bowling_team_id=innings.batting_team_id,
                        target_runs=innings.total_runs + 1,
                    )

                # Restart demo match automatically.
                elif match.is_demo:
                    match.cycle_number += 1

                    await create_innings(
                        db,
                        match,
                        innings_number=1,
                        batting_team_id=match.team_a_id,
                        bowling_team_id=match.team_b_id,
                    )

                # Complete non-demo match.
                else:
                    match.status = "completed"

        # Return only after successful database commit.
        return snapshot
