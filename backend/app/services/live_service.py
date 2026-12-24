import asyncio
import logging
import time

from app.services.cricket_engine import simulate_ball
from app.services.prediction_service import get_leaderboard
from app.websocket.manager import manager


logger = logging.getLogger(__name__)

simulation_lock = asyncio.Lock()


# =====================================================
# LEADERBOARD BROADCAST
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
# LIVE BALL BROADCAST
# =====================================================

async def simulate_and_broadcast(
    match_id: str = "demo",
) -> dict:

    async with simulation_lock:

        ball = await simulate_ball(match_id)

        # Broadcast ball immediately after database commit.
        message = {
            **ball,
            "publishedAt": time.time(),
        }

        await manager.broadcast(
            match_id=match_id,
            message=message,
        )

        # Update leaderboard after scoring.
        if (
            ball.get("overCompleted")
            or ball.get("inningsCompleted")
        ):

            await broadcast_leaderboard(match_id)

        return ball