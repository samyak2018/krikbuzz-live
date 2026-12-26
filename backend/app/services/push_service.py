
import asyncio
import json
import logging

from sqlalchemy import select, update
from pywebpush import webpush, WebPushException

from app.core.push_config import push_settings
from app.db.session import AsyncSessionLocal
from app.models.push_subscription import PushSubscription


logger = logging.getLogger(__name__)

push_tasks: set[asyncio.Task] = set()

delivery_limit = asyncio.Semaphore(5)


async def deactivate_subscription(subscription_id: int):

    async with AsyncSessionLocal() as db:

        async with db.begin():

            await db.execute(
                update(PushSubscription)
                .where(
                    PushSubscription.id == subscription_id
                )
                .values(is_active=False)
            )


async def send_notification(subscription, payload: dict):

    async with delivery_limit:

        try:

            await asyncio.to_thread(
                webpush,
                subscription_info={
                    "endpoint": subscription.endpoint,
                    "keys": {
                        "p256dh": subscription.p256dh,
                        "auth": subscription.auth,
                    },
                },
                data=json.dumps(payload),
                vapid_private_key=push_settings.VAPID_PRIVATE_KEY,
                vapid_claims={
                    "sub": push_settings.VAPID_SUBJECT,
                },
                ttl=120,
                timeout=10,
            )

            logger.info(
                "Wicket push delivered | Subscription: %s",
                subscription.id,
            )

        except WebPushException as exc:

            status = (
                exc.response.status_code
                if exc.response is not None
                else None
            )

            if status in (404, 410):

                await deactivate_subscription(
                    subscription.id
                )

            else:

                logger.warning(
                    "Push delivery failed | Status: %s",
                    status,
                )

        except Exception:

            logger.exception("Push notification failed")


async def notify_wicket(match_id: str, ball: dict):

    if not push_settings.ready:
        return

    try:

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(PushSubscription).where(
                    PushSubscription.match_id == match_id,
                    PushSubscription.is_active.is_(True),
                )
            )

            subscriptions = result.scalars().all()

        payload = {
            "title": "WICKET! - Krikbuzz Live",
            "body": (
                f"Wicket falls! Score: "
                f"{ball['totalRuns']}/{ball['wickets']} "
                f"after {ball['overs']} overs."
            ),
            "tag": f"{match_id}-wicket-{ball['seq']}",
            "url": "/#live",
        }

        await asyncio.gather(
            *[
                send_notification(subscription, payload)
                for subscription in subscriptions
            ],
            return_exceptions=True,
        )

    except Exception:

        logger.exception(
            "Wicket notification processing failed"
        )


def enqueue_wicket_notification(
    match_id: str,
    ball: dict,
):

    if not push_settings.ready:
        return

    if not ball.get("isWicket"):
        return

    if len(push_tasks) >= 50:

        logger.warning("Push task capacity reached")
        return

    task = asyncio.create_task(
        notify_wicket(match_id, dict(ball))
    )

    push_tasks.add(task)

    task.add_done_callback(push_tasks.discard)
