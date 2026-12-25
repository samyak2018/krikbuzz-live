import asyncio
import logging

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.core.config import settings

from app.core.summary_queue import (
    SummaryJob,
    summary_queue,
)

from app.db.session import AsyncSessionLocal

from app.models.innings_summary import InningsSummary

from app.services.innings_statistics_service import (
    get_completed_innings_statistics,
)

from app.services.innings_summary_service import (
    generate_innings_summary,
)

from app.websocket.manager import manager

logger = logging.getLogger(__name__)

# =====================================================
# CHECK EXISTING SUMMARY
# =====================================================

async def summary_exists(
    innings_id: int,
) -> bool:

    async with AsyncSessionLocal() as db:

        result = await db.execute(
            select(InningsSummary.id)
            .where(
                InningsSummary.innings_id == innings_id,
                InningsSummary.status.in_(
                    ["generated", "failed"]
                ),
            )
        )

        return result.scalar_one_or_none() is not None

# =====================================================
# SAVE SUMMARY
# =====================================================

async def save_summary(
    innings_id: int,
    highlights: list[str],
    status: str,
) -> bool:

    statement = insert(InningsSummary).values(
        innings_id=innings_id,
        highlights=highlights,
        status=status,
        model_name=(
            settings.GROQ_MODEL
            if status == "generated"
            else None
        ),
        generated_at=datetime.now(timezone.utc),
    )

    statement = statement.on_conflict_do_update(
        index_elements=[
            InningsSummary.innings_id
        ],

        set_={
            "highlights": statement.excluded.highlights,
            "status": statement.excluded.status,
            "model_name": statement.excluded.model_name,
            "generated_at": statement.excluded.generated_at,
        },

        where=(
            InningsSummary.status == "pending"
        ),

    ).returning(InningsSummary.id)

    async with AsyncSessionLocal() as db:

        async with db.begin():

            result = await db.execute(statement)

            saved_id = result.scalar_one_or_none()

    return saved_id is not None

# =====================================================
# PROCESS SUMMARY JOB
# =====================================================

async def process_summary_job(
    job: SummaryJob,
):

    statistics = (
        await get_completed_innings_statistics(
            match_id=job.match_id,
            cycle=job.cycle,
            innings_number=job.innings_number,
        )
    )

    if statistics is None:

        logger.warning(
            "Completed innings not found | "
            "Match: %s | Cycle: %s | Innings: %s",
            job.match_id,
            job.cycle,
            job.innings_number,
        )

        return

    innings_id = statistics["inningsId"]

    if await summary_exists(innings_id):

        logger.info(
            "Summary already exists | Innings ID: %s",
            innings_id,
        )

        return

    # Generate AI summary without holding
    # an open database transaction.

    highlights, status = (
        await generate_innings_summary(
            statistics
        )
    )

    saved = await save_summary(
        innings_id=innings_id,
        highlights=highlights,
        status=status,
    )

    if not saved:
        return

    # Broadcast only after successful persistence.

    await manager.broadcast(
        job.match_id,
        {
            "type": "innings_summary",
            "matchId": job.match_id,
            "inningsId": innings_id,
            "cycle": job.cycle,
            "innings": job.innings_number,
            "highlights": highlights,
            "status": status,
        },
    )

    logger.info(
        "Innings summary saved | Match: %s | "
        "Cycle: %s | Innings: %s | Status: %s",
        job.match_id,
        job.cycle,
        job.innings_number,
        status,
    )

# =====================================================
# BACKGROUND WORKER
# =====================================================

async def run_summary_worker():

    logger.info(
        "AI innings summary worker started"
    )

    try:

        while True:

            job = await summary_queue.get()

            try:

                await process_summary_job(job)

            except asyncio.CancelledError:

                raise

            except Exception:

                logger.exception(
                    "Summary job failed | Match: %s | "
                    "Cycle: %s | Innings: %s",
                    job.match_id,
                    job.cycle,
                    job.innings_number,
                )

            finally:

                summary_queue.task_done()

    finally:

        logger.info(
            "AI innings summary worker stopped"
        )