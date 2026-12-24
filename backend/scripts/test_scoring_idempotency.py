import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.match import Match
from app.models.innings import Innings
from app.models.over import Over
from app.models.prediction import Prediction
from app.services.prediction_service import (
    score_over_predictions,
)


async def get_prediction_state(db, over_id):

    result = await db.execute(
        select(
            Prediction.id,
            Prediction.status,
            Prediction.points,
            Prediction.actual_bucket,
            Prediction.scored_at,
        )
        .where(Prediction.over_id == over_id)
        .order_by(Prediction.id)
    )

    return [tuple(row) for row in result.all()]


async def test_scoring_idempotency():

    async with AsyncSessionLocal() as db:

        await db.begin()

        try:
            print("Starting scoring idempotency test...")

            match = await db.scalar(
                select(Match)
                .where(Match.id == "demo")
                .with_for_update()
            )

            assert match is not None
            assert match.cycle_number == 8

            innings = await db.scalar(
                select(Innings).where(
                    Innings.match_id == "demo",
                    Innings.cycle_number == 8,
                    Innings.innings_number == 1,
                )
            )

            assert innings is not None

            over = await db.scalar(
                select(Over).where(
                    Over.innings_id == innings.id,
                    Over.over_number == 20,
                )
            )

            assert over is not None
            assert not over.is_completed
            assert not over.predictions_scored

            before = await get_prediction_state(
                db, over.id
            )

            assert len(before) >= 2
            assert all(
                row[1] == "pending" for row in before
            )

            print(f"Predictions found: {len(before)}")

            # Verify incomplete overs cannot be scored.
            result = await score_over_predictions(
                db, over
            )

            assert result is False

            print("Incomplete over rejection: PASSED")

            # Temporarily simulate a completed over.
            over.total_runs = 8
            over.legal_balls = 6
            over.is_completed = True
            over.predictions_locked = True

            await db.flush()

            # First scoring attempt.
            first_result = await score_over_predictions(
                db, over
            )

            await db.flush()

            first_state = await get_prediction_state(
                db, over.id
            )

            assert first_result is True
            assert over.predictions_scored is True

            for row in first_state:

                assert row[1] == "scored"
                assert row[2] == 10
                assert row[3] == "6-10"
                assert row[4] is not None

            print("First scoring attempt: PASSED")

            # Second scoring attempt.
            second_result = await score_over_predictions(
                db, over
            )

            await db.flush()

            second_state = await get_prediction_state(
                db, over.id
            )

            assert second_result is False
            assert first_state == second_state

            print("Repeated scoring rejection: PASSED")

            print(
                "Total points:",
                sum(row[2] for row in second_state),
            )

            print("\nSCORING IDEMPOTENCY TEST PASSED")

        finally:
            await db.rollback()

            print("Transaction rolled back.")
            print("Original database state preserved.")


async def main():

    try:
        await test_scoring_idempotency()

    finally:
        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )