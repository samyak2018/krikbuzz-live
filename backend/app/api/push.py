
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from sqlalchemy import update
from sqlalchemy.dialects.postgresql import insert

from app.core.dependencies import CurrentUser
from app.core.push_config import push_settings

from app.db.session import AsyncSessionLocal
from app.models.match import Match
from app.models.push_subscription import PushSubscription


router = APIRouter(
    prefix="/api",
    tags=["Push Notifications"],
)


class PushKeys(BaseModel):
    p256dh: str = Field(min_length=1, max_length=255)
    auth: str = Field(min_length=1, max_length=255)


class SubscriptionRequest(BaseModel):
    endpoint: str = Field(min_length=1, max_length=2048)
    keys: PushKeys


class UnsubscribeRequest(BaseModel):
    endpoint: str = Field(min_length=1, max_length=2048)


def validate_endpoint(endpoint: str):

    try:
        parsed = urlsplit(endpoint)
        host = parsed.hostname or ""

        allowed = (
            host == "fcm.googleapis.com"
            or host == "updates.push.services.mozilla.com"
            or host == "web.push.apple.com"
            or host.endswith(".notify.windows.com")
            or host.endswith(".push.apple.com")
        )

        if (
            parsed.scheme != "https"
            or not allowed
            or parsed.username
            or parsed.password
            or parsed.port not in (None, 443)
        ):
            raise ValueError()

    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Unsupported push notification endpoint",
        )


@router.get("/push/public-key")
async def get_public_key():

    return {
        "enabled": push_settings.ready,
        "publicKey": (
            push_settings.VAPID_PUBLIC_KEY
            if push_settings.ready
            else ""
        ),
    }


@router.post("/matches/{match_id}/push/subscribe")
async def subscribe(
    match_id: str,
    payload: SubscriptionRequest,
    current_user: CurrentUser,
):

    if not push_settings.ready:
        raise HTTPException(
            status_code=503,
            detail="Push notifications are unavailable",
        )

    validate_endpoint(payload.endpoint)

    async with AsyncSessionLocal() as db:

        async with db.begin():

            match = await db.get(Match, match_id)

            if match is None:
                raise HTTPException(
                    status_code=404,
                    detail="Match not found",
                )

            statement = insert(PushSubscription).values(
                user_id=current_user.id,
                match_id=match_id,
                endpoint=payload.endpoint,
                p256dh=payload.keys.p256dh,
                auth=payload.keys.auth,
                is_active=True,
            )

            statement = statement.on_conflict_do_update(
                constraint="uq_push_endpoint_match",
                set_={
                    "user_id": current_user.id,
                    "p256dh": payload.keys.p256dh,
                    "auth": payload.keys.auth,
                    "is_active": True,
                },
            )

            await db.execute(statement)

    return {"subscribed": True}


@router.post("/matches/{match_id}/push/unsubscribe")
async def unsubscribe(
    match_id: str,
    payload: UnsubscribeRequest,
    current_user: CurrentUser,
):

    async with AsyncSessionLocal() as db:

        async with db.begin():

            await db.execute(
                update(PushSubscription)
                .where(
                    PushSubscription.match_id == match_id,
                    PushSubscription.user_id == current_user.id,
                    PushSubscription.endpoint == payload.endpoint,
                )
                .values(is_active=False)
            )

    return {"subscribed": False}

