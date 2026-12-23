
import asyncio
import time

from app.services.cricket_engine import simulate_ball
from app.websocket.manager import manager


simulation_lock = asyncio.Lock()


async def simulate_and_broadcast(
    match_id: str = "demo",
) -> dict:

    async with simulation_lock:

        ball = await simulate_ball(match_id)

        # Record time immediately after database commit.
        message = {
            **ball,
            "publishedAt": time.time(),
        }

        await manager.broadcast(
            match_id=match_id,
            message=message,
        )

        return ball
