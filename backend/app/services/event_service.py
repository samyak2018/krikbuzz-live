import asyncio
import json
import logging

from typing import Any
from uuid import uuid4

from app.core.config import settings
from app.core.redis_client import get_redis


logger = logging.getLogger("uvicorn.error")

INSTANCE_ID = uuid4().hex


# =====================================================
# PUBLISH DISTRIBUTED EVENT
# =====================================================

async def publish_event(
    match_id: str,
    message: dict[str, Any],
) -> bool:

    client = get_redis()

    if client is None:
        return False

    event = {
        "instanceId": INSTANCE_ID,
        "matchId": match_id,
        "message": message,
    }

    try:

        await client.publish(
            settings.REDIS_CHANNEL,
            json.dumps(event),
        )

        return True

    except Exception:

        logger.exception(
            "Redis event publication failed"
        )

        return False


# =====================================================
# DISTRIBUTED EVENT SUBSCRIBER
# =====================================================

async def run_event_subscriber(
    ready_event: asyncio.Event,
):

    from app.websocket.manager import manager

    client = get_redis()

    if client is None:

        ready_event.set()
        return

    while True:

        try:

            async with client.pubsub() as pubsub:

                await pubsub.subscribe(
                    settings.REDIS_CHANNEL
                )

                # Wait for subscription confirmation.

                while True:

                    confirmation = await pubsub.get_message(
                        ignore_subscribe_messages=False,
                        timeout=1.0,
                    )

                    if (
                        confirmation
                        and confirmation["type"] == "subscribe"
                    ):
                        break

                ready_event.set()

                logger.info(
                    "Redis event subscriber ready"
                )

                while True:

                    event = await pubsub.get_message(
                        ignore_subscribe_messages=True,
                        timeout=1.0,
                    )

                    if event is None:
                        continue

                    try:

                        payload = json.loads(
                            event["data"]
                        )

                        # Prevent duplicate local delivery.

                        if (
                            payload["instanceId"]
                            == INSTANCE_ID
                        ):
                            continue

                        await manager.broadcast_local(
                            match_id=payload["matchId"],
                            message=payload["message"],
                        )

                    except (
                        ValueError,
                        KeyError,
                        TypeError,
                    ):

                        logger.warning(
                            "Invalid Redis event ignored"
                        )

        except asyncio.CancelledError:

            raise

        except Exception:

            logger.exception(
                "Redis subscriber disconnected"
            )

            await asyncio.sleep(2)