
import asyncio
import logging
import time

from app.services.live_service import simulate_and_broadcast


logger = logging.getLogger("uvicorn.error")

BALL_INTERVAL = 2.0
RETRY_INTERVAL = 3.0


async def wait_or_stop(stop_event, delay):
    if delay <= 0:
        return

    try:
        await asyncio.wait_for(
            stop_event.wait(),
            timeout=delay,
        )
    except asyncio.TimeoutError:
        pass


async def run_simulator(
    stop_event: asyncio.Event,
    match_id: str = "demo",
):
    logger.info(
        "Live simulator started | Match: %s",
        match_id,
    )

    try:
        while not stop_event.is_set():

            started_at = time.monotonic()

            try:
                ball = await simulate_and_broadcast(match_id)

                elapsed = time.monotonic() - started_at

                logger.info(
                    "LIVE | Match: %s | Seq: %s | "
                    "Score: %s/%s | Overs: %s | "
                    "Processing: %.3fs",
                    match_id,
                    ball["seq"],
                    ball["totalRuns"],
                    ball["wickets"],
                    ball["overs"],
                    elapsed,
                )

                # WebSocket broadcasting will be
                # integrated in the next phase.

                delay = max(
                    0.0,
                    BALL_INTERVAL - elapsed,
                )

                await wait_or_stop(
                    stop_event,
                    delay,
                )

            except asyncio.CancelledError:
                raise

            except Exception:
                logger.exception(
                    "Simulator error | Match: %s",
                    match_id,
                )

                await wait_or_stop(
                    stop_event,
                    RETRY_INTERVAL,
                )

    finally:
        logger.info(
            "Live simulator stopped | Match: %s",
            match_id,
        )
