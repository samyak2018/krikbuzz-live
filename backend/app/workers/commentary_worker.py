import asyncio
import logging

from sqlalchemy import select, update, cast
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import aliased

from app.core.commentary_queue import (
    CommentaryJob,
    commentary_queue,
)

from app.db.session import AsyncSessionLocal
from app.models.ball import Ball
from app.models.player import Player

from app.services.commentary_service import (
    generate_ball_commentary,
)

from app.websocket.manager import manager


logger = logging.getLogger("uvicorn.error")


# =====================================================
# FETCH ACTUAL BALL DATA
# =====================================================

async def get_ball_context(
    job: CommentaryJob,
) -> dict | None:

    batter = aliased(Player)
    bowler = aliased(Player)

    async with AsyncSessionLocal() as db:

        query = (
            select(
                Ball.score_snapshot,
                batter.name,
                bowler.name,
            )
            .join(
                batter,
                Ball.batter_id == batter.id,
            )
            .join(
                bowler,
                Ball.bowler_id == bowler.id,
            )
            .where(
                Ball.match_id == job.match_id,
                Ball.seq == job.seq,
                Ball.commentary_status == "pending",
            )
        )

        result = await db.execute(query)

        row = result.one_or_none()

        if row is None:
            return None

        snapshot, batter_name, bowler_name = row

        context = dict(snapshot)

        context["batterName"] = batter_name
        context["bowlerName"] = bowler_name

        return context


# =====================================================
# PERSIST COMMENTARY
# =====================================================

async def save_commentary(
    job: CommentaryJob,
    commentary: str,
    status: str,
) -> bool:

    async with AsyncSessionLocal() as db:

        async with db.begin():

            snapshot_update = {
                "commentary": commentary,
                "commentaryStatus": status,
            }

            statement = (
                update(Ball)
                .where(
                    Ball.match_id == job.match_id,
                    Ball.seq == job.seq,
                    Ball.commentary_status == "pending",
                )
                .values(
                    commentary=commentary,
                    commentary_status=status,
                    score_snapshot=Ball.score_snapshot.op("||")(
                        cast(snapshot_update, JSONB)
                    ),
                )
                .returning(Ball.id)
            )

            result = await db.execute(statement)

            saved_id = result.scalar_one_or_none()

        return saved_id is not None

# =====================================================
# PROCESS SINGLE COMMENTARY JOB
# =====================================================

async def process_commentary_job(
    job: CommentaryJob,
):

    context = await get_ball_context(job)

    if context is None:

        logger.debug(
            "Commentary job skipped | Match: %s | Seq: %s",
            job.match_id,
            job.seq,
        )

        return

    # AI processing happens outside the DB session.

    commentary, status = (
        await generate_ball_commentary(context)
    )

    saved = await save_commentary(
        job=job,
        commentary=commentary,
        status=status,
    )

    if not saved:
        return

    # Broadcast only after successful database commit.

    message = {
        "type": "commentary",
        "matchId": job.match_id,
        "ballSeq": job.seq,
        "cycle": context["cycle"],
        "innings": context["innings"],
        "commentary": commentary,
        "commentaryStatus": status,
    }

    await manager.broadcast(
        match_id=job.match_id,
        message=message,
    )

    logger.info(
        "COMMENTARY | Match: %s | Seq: %s | Status: %s",
        job.match_id,
        job.seq,
        status,
    )


# =====================================================
# BACKGROUND COMMENTARY WORKER
# =====================================================

async def run_commentary_worker():

    logger.info("AI commentary worker started")

    try:

        while True:

            job = await commentary_queue.get()

            try:

                await process_commentary_job(job)

            except asyncio.CancelledError:

                raise

            except Exception:

                logger.exception(
                    "Commentary processing failed | "
                    "Match: %s | Seq: %s",
                    job.match_id,
                    job.seq,
                )

            finally:

                commentary_queue.task_done()

    finally:

        logger.info("AI commentary worker stopped")