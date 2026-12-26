from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, func, case, update
from sqlalchemy.exc import IntegrityError

from app.db.session import AsyncSessionLocal
from app.models.match import Match
from app.models.innings import Innings
from app.models.over import Over
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
    LeaderboardEntry,
    LeaderboardResponse,
)


BUCKET_ORDER = {
    "0-5": 0,
    "6-10": 1,
    "11+": 2,
}


# =====================================================
# SCORING RULES
# =====================================================

def get_runs_bucket(runs: int) -> str:
    if runs <= 5:
        return "0-5"

    if runs <= 10:
        return "6-10"

    return "11+"


def calculate_points(
    predicted_bucket: str,
    actual_bucket: str,
) -> int:

    difference = abs(
        BUCKET_ORDER[predicted_bucket]
        - BUCKET_ORDER[actual_bucket]
    )

    if difference == 0:
        return 10

    if difference == 1:
        return 3

    return 0


# =====================================================
# SUBMIT PREDICTION
# =====================================================

async def submit_prediction(
    match_id: str,
    user_id,
    request: PredictionRequest,
) -> PredictionResponse:

    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():

                # Same lock used by the cricket engine.
                result = await db.execute(
                    select(Match)
                    .where(Match.id == match_id)
                    .with_for_update()
                )

                match = result.scalar_one_or_none()

                if match is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Match not found",
                    )

                if match.status != "live":
                    raise HTTPException(
                        status_code=409,
                        detail="Match is not live",
                    )

                if request.over > match.overs_per_innings:
                    raise HTTPException(
                        status_code=422,
                        detail="Invalid over number",
                    )

                result = await db.execute(
                    select(Innings).where(
                        Innings.match_id == match_id,
                        Innings.cycle_number
                        == match.cycle_number,
                        Innings.innings_number
                        == request.innings,
                        Innings.is_completed.is_(False),
                    )
                )

                innings = result.scalar_one_or_none()

                if innings is None:
                    raise HTTPException(
                        status_code=409,
                        detail="Innings is not active",
                    )

                current_over = (
                    innings.legal_balls // 6 + 1
                )

                result = await db.execute(
                    select(Over).where(
                        Over.innings_id == innings.id,
                        Over.over_number == current_over,
                    )
                )

                active_over = result.scalar_one_or_none()

                next_over = current_over

                if (
                    active_over is not None
                    and active_over.predictions_locked
                ):
                    next_over += 1

                if request.over != next_over:
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            "Predictions are only allowed "
                            "for the next unstarted over"
                        ),
                    )

                result = await db.execute(
                    select(Over).where(
                        Over.innings_id == innings.id,
                        Over.over_number == request.over,
                    )
                )

                over = result.scalar_one_or_none()

                # Create upcoming over before its first ball.
                if over is None:
                    over = Over(
                        innings_id=innings.id,
                        over_number=request.over,
                        bowler_id=None,
                        total_runs=0,
                        legal_balls=0,
                        wickets=0,
                        predictions_locked=False,
                        predictions_scored=False,
                        is_completed=False,
                        started_at=None,
                    )

                    db.add(over)
                    await db.flush()

                if (
                    over.predictions_locked
                    or over.is_completed
                    or over.started_at is not None
                ):
                    raise HTTPException(
                        status_code=409,
                        detail="Predictions are locked",
                    )

                result = await db.execute(
                    select(Prediction.id).where(
                        Prediction.user_id == user_id,
                        Prediction.over_id == over.id,
                    )
                )

                if result.scalar_one_or_none() is not None:
                    raise HTTPException(
                        status_code=409,
                        detail="Prediction already submitted",
                    )

                prediction = Prediction(
                    user_id=user_id,
                    match_id=match_id,
                    over_id=over.id,
                    bucket=request.bucket,
                    status="pending",
                )

                db.add(prediction)
                await db.flush()
                await db.refresh(prediction)

                response = PredictionResponse(
                    id=prediction.id,
                    matchId=match_id,
                    innings=innings.innings_number,
                    over=over.over_number,
                    cycle=match.cycle_number,
                    bucket=prediction.bucket,
                    status=prediction.status,
                    actualBucket=prediction.actual_bucket,
                    points=prediction.points,
                    createdAt=prediction.created_at,
                )

            return response

    except IntegrityError as exc:
        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            and getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None,
            ) == "uq_prediction_user_over"
        ):
            raise HTTPException(
                status_code=409,
                detail="Prediction already submitted",
            ) from exc

        raise


# =====================================================
# AUTOMATIC PREDICTION SCORING
# =====================================================

async def score_over_predictions(db, over: Over):

    if not over.is_completed:
        return False

    if over.predictions_scored:
        return False

    actual_bucket = get_runs_bucket(over.total_runs)

    points_expression = case(
        *[
            (
                Prediction.bucket == bucket,
                calculate_points(bucket, actual_bucket),
            )
            for bucket in BUCKET_ORDER
        ],
        else_=0,
    )

    await db.execute(
        update(Prediction)
        .where(
            Prediction.over_id == over.id,
            Prediction.status == "pending",
        )
        .values(
            actual_bucket=actual_bucket,
            points=points_expression,
            status="scored",
            scored_at=datetime.now(timezone.utc),
        )
    )

    over.predictions_scored = True

    return True


# =====================================================
# CANCEL PREDICTIONS FOR UNPLAYED OVERS
# =====================================================

async def cancel_unplayed_predictions(
    db,
    innings_id: int,
):

    unplayed_overs = select(Over.id).where(
        Over.innings_id == innings_id,
        Over.started_at.is_(None),
        Over.predictions_locked.is_(False),
    )

    await db.execute(
        update(Prediction)
        .where(
            Prediction.over_id.in_(unplayed_overs),
            Prediction.status == "pending",
        )
        .values(status="cancelled")
    )


# =====================================================
# LEADERBOARD
# =====================================================

async def get_leaderboard(
    match_id: str,
) -> LeaderboardResponse:

    async with AsyncSessionLocal() as db:

        match = await db.get(Match, match_id)

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

        total_points = func.coalesce(
            func.sum(Prediction.points), 0
        )

        correct_predictions = func.sum(
            case(
                (Prediction.points == 10, 1),
                else_=0,
            )
        )

        result = await db.execute(
            select(
                User.id.label("user_id"),
                User.name.label("name"),
                total_points.label("points"),
                func.count(Prediction.id).label(
                    "total_predictions"
                ),
                correct_predictions.label(
                    "correct_predictions"
                ),
            )
            .join(
                Prediction,
                Prediction.user_id == User.id,
            )
            .where(
                Prediction.match_id == match_id,
                Prediction.status == "scored",
            )
            .group_by(User.id, User.name)
            .order_by(
                total_points.desc(),
                correct_predictions.desc(),
                User.id.asc(),
            )
        )

        leaderboard = [
            LeaderboardEntry(
                rank=index,
                userId=row.user_id,
                name=row.name,
                points=row.points,
                totalPredictions=row.total_predictions,
                correctPredictions=row.correct_predictions,
            )
            for index, row in enumerate(
                result.all(),
                start=1,
            )
        ]

        return LeaderboardResponse(
            matchId=match_id,
            leaderboard=leaderboard,
        )


# =====================================================
# PREDICTION AVAILABILITY
# =====================================================

async def get_prediction_availability(match_id: str):

    async with AsyncSessionLocal() as db:

        match = await db.get(Match, match_id)

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

        result = await db.execute(
            select(Innings).where(
                Innings.match_id == match_id,
                Innings.cycle_number == match.cycle_number,
                Innings.is_completed.is_(False),
            )
        )

        innings = result.scalar_one_or_none()

        if innings is None or match.status != "live":
            return {
                "matchId": match_id,
                "cycle": match.cycle_number,
                "innings": None,
                "over": None,
                "isOpen": False,
            }

        current_over = innings.legal_balls // 6 + 1

        result = await db.execute(
            select(Over).where(
                Over.innings_id == innings.id,
                Over.over_number == current_over,
            )
        )

        active_over = result.scalar_one_or_none()

        next_over = current_over

        if (
            active_over is not None
            and active_over.predictions_locked
        ):
            next_over += 1

        is_open = next_over <= match.overs_per_innings

        return {
            "matchId": match_id,
            "cycle": match.cycle_number,
            "innings": innings.innings_number,
            "over": next_over if is_open else None,
            "isOpen": is_open,
        }

# =====================================================
# PERSONAL PREDICTION HISTORY
# =====================================================

async def get_user_predictions(
    match_id: str,
    user_id,
) -> list[PredictionResponse]:

    async with AsyncSessionLocal() as db:

        if await db.get(Match, match_id) is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

        result = await db.execute(
            select(Prediction, Over, Innings)
            .join(
                Over,
                Prediction.over_id == Over.id,
            )
            .join(
                Innings,
                Over.innings_id == Innings.id,
            )
            .where(
                Prediction.match_id == match_id,
                Prediction.user_id == user_id,
            )
            .order_by(Prediction.id.desc())
            .limit(100)
        )

        return [
            PredictionResponse(
                id=prediction.id,
                matchId=prediction.match_id,
                innings=innings.innings_number,
                over=over.over_number,
                cycle=innings.cycle_number,
                bucket=prediction.bucket,
                status=prediction.status,
                actualBucket=prediction.actual_bucket,
                points=prediction.points,
                createdAt=prediction.created_at,
            )
            for prediction, over, innings in result.all()
        ]