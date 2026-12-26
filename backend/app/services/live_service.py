import asyncio
import logging
import time

from sqlalchemy import update

from app.db.session import AsyncSessionLocal
from app.models.ball import Ball

from app.services.cricket_engine import simulate_ball
from app.services.push_service import enqueue_wicket_notification
from app.services.prediction_service import get_leaderboard

from app.core.commentary_queue import enqueue_commentary
from app.core.summary_queue import enqueue_summary

from app.websocket.manager import manager


logger = logging.getLogger(__name__)

simulation_lock = asyncio.Lock()


# =====================================================
# BROADCAST LEADERBOARD
# =====================================================

async def broadcast_leaderboard(match_id: str):

    try:

        leaderboard = await get_leaderboard(match_id)

        message = {
            "type": "leaderboard",
            **leaderboard.model_dump(mode="json"),
        }

        await manager.broadcast(
            match_id=match_id,
            message=message,
        )

        logger.info(
            "Leaderboard broadcast | Match: %s",
            match_id,
        )

    except Exception:

        logger.exception(
            "Leaderboard broadcast failed | Match: %s",
            match_id,
        )


# =====================================================
# HANDLE COMMENTARY QUEUE FAILURE
# =====================================================

async def mark_commentary_fallback(
    match_id: str,
    ball: dict,
):

    snapshot = {
        **ball,
        "commentaryStatus": "fallback",
    }

    async with AsyncSessionLocal() as db:

        async with db.begin():

            await db.execute(
                update(Ball)
                .where(
                    Ball.match_id == match_id,
                    Ball.seq == ball["seq"],
                    Ball.commentary_status == "pending",
                )
                .values(
                    commentary_status="fallback",
                    score_snapshot=snapshot,
                )
            )

    ball["commentaryStatus"] = "fallback"


# =====================================================
# SIMULATE AND BROADCAST
# =====================================================

async def simulate_and_broadcast(
    match_id: str = "demo",
) -> dict:

    started_at = time.perf_counter()

    async with simulation_lock:

        lock_acquired = time.perf_counter()

        # =========================================
        # DATABASE SIMULATION
        # =========================================

        db_started = time.perf_counter()

        ball = await simulate_ball(match_id)

        db_elapsed = time.perf_counter() - db_started

        # =========================================
        # BALL BROADCAST
        # =========================================

        broadcast_started = time.perf_counter()

        message = {
            **ball,
            "publishedAt": time.time(),
        }

        await manager.broadcast(
            match_id=match_id,
            message=message,
        )

        broadcast_elapsed = (
            time.perf_counter() - broadcast_started
        )

        # =========================================
        # COMMENTARY QUEUE
        # =========================================

        enqueue_wicket_notification(match_id, ball)

        commentary_started = time.perf_counter()

        if ball.get("commentaryStatus") == "pending":

            queued = enqueue_commentary(
                match_id=match_id,
                seq=ball["seq"],
            )

            if not queued:

                try:

                    await mark_commentary_fallback(
                        match_id,
                        ball,
                    )

                    await manager.broadcast(
                        match_id=match_id,
                        message={
                            "type": "commentary",
                            "matchId": match_id,
                            "ballSeq": ball["seq"],
                            "cycle": ball["cycle"],
                            "innings": ball["innings"],
                            "commentary": ball["commentary"],
                            "commentaryStatus": "fallback",
                        },
                    )

                except Exception:

                    logger.exception(
                        "Commentary fallback update failed"
                    )

        commentary_elapsed = (
            time.perf_counter() - commentary_started
        )

        # =========================================
        # INNINGS SUMMARY
        # =========================================

        summary_started = time.perf_counter()

        if ball.get("inningsCompleted"):

            enqueue_summary(
                match_id=match_id,
                cycle=ball["cycle"],
                innings_number=ball["innings"],
            )

        summary_elapsed = (
            time.perf_counter() - summary_started
        )

        # =========================================
        # LEADERBOARD
        # =========================================

        leaderboard_started = time.perf_counter()

        if (
            ball.get("overCompleted")
            or ball.get("inningsCompleted")
        ):

            await broadcast_leaderboard(match_id)

        leaderboard_elapsed = (
            time.perf_counter() - leaderboard_started
        )

        # =========================================
        # PERFORMANCE METRICS
        # =========================================

        total_elapsed = (
            time.perf_counter() - started_at
        )

        logger.warning(
            "PERF | Seq: %s | "
            "Lock: %.3fs | "
            "DB: %.3fs | "
            "Broadcast: %.3fs | "
            "Commentary: %.3fs | "
            "Summary: %.3fs | "
            "Leaderboard: %.3fs | "
            "Total: %.3fs | "
            "OverCompleted: %s | "
            "InningsCompleted: %s",
            ball["seq"],
            lock_acquired - started_at,
            db_elapsed,
            broadcast_elapsed,
            commentary_elapsed,
            summary_elapsed,
            leaderboard_elapsed,
            total_elapsed,
            ball.get("overCompleted"),
            ball.get("inningsCompleted"),
        )

        return ball