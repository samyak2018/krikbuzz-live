import asyncio
import logging
import time

from app.services.cricket_engine import simulate_ball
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
# SIMULATE AND BROADCAST
# =====================================================

async def simulate_and_broadcast(
    match_id: str = "demo",
) -> dict:

    async with simulation_lock:

        ball = await simulate_ball(match_id)

        # Broadcast live score immediately.

        message = {
            **ball,
            "publishedAt": time.time(),
        }

        await manager.broadcast(
            match_id=match_id,
            message=message,
        )

        # Submit AI commentary without waiting.

        enqueue_commentary(
            match_id=match_id,
            seq=ball["seq"],
        )

        # Submit completed innings for AI summary.
        # Use the completed ball's cycle and innings,
        # not the current match cycle.

        if ball.get("inningsCompleted"):

            queued = enqueue_summary(
                match_id=match_id,
                cycle=ball["cycle"],
                innings_number=ball["innings"],
            )

            logger.info(
                "Innings summary queued | "
                "Match: %s | Cycle: %s | "
                "Innings: %s | Queued: %s",
                match_id,
                ball["cycle"],
                ball["innings"],
                queued,
            )

        # Update leaderboard after scoring.

        if (
            ball.get("overCompleted")
            or ball.get("inningsCompleted")
        ):

            await broadcast_leaderboard(match_id)

        return ball