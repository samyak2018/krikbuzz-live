import logging

from fastapi import HTTPException
from sqlalchemy import select

from app.core.rate_limiter import chat_rate_limiter
from app.db.session import AsyncSessionLocal

from app.models.chat_message import ChatMessage
from app.models.match import Match
from app.models.user import User

from app.schemas.chat import (
    ChatMessageResponse,
    ChatHistoryResponse,
)

from app.services.moderation_service import moderate_message
from app.websocket.manager import manager


logger = logging.getLogger(__name__)


async def send_chat_message(
    match_id: str,
    user: User,
    text: str,
) -> ChatMessageResponse:

    # Apply rate limit per authenticated user.
    await chat_rate_limiter.check(str(user.id))

    # Verify that the match exists.
    async with AsyncSessionLocal() as db:

        match = await db.get(Match, match_id)

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

    # AI moderation outside the database transaction.
    moderation = await moderate_message(text)

    if moderation.status == "failed":

        raise HTTPException(
            status_code=503,
            detail="Moderation temporarily unavailable",
        )

    if moderation.status == "blocked":

        raise HTTPException(
            status_code=422,
            detail="Message violates chat guidelines",
        )

    # Persist approved messages.
    async with AsyncSessionLocal() as db:

        async with db.begin():

            message = ChatMessage(
                match_id=match_id,
                user_id=user.id,
                text=text,
                moderation_status="approved",
                moderation_reason=moderation.reason,
            )

            db.add(message)

            await db.flush()
            await db.refresh(message)

            response = ChatMessageResponse(
                id=message.id,
                matchId=match_id,
                userId=user.id,
                name=user.name,
                text=message.text,
                createdAt=message.created_at,
            )

    # Broadcast only after successful database commit.
    try:

        await manager.broadcast(
            match_id=match_id,
            message={
                "type": "chat",
                **response.model_dump(mode="json"),
            },
        )

    except Exception:

        logger.exception(
            "Chat broadcast failed | Match: %s",
            match_id,
        )

    return response


async def get_chat_history(
    match_id: str,
    limit: int = 50,
) -> ChatHistoryResponse:

    async with AsyncSessionLocal() as db:

        match = await db.get(Match, match_id)

        if match is None:

            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

        result = await db.execute(
            select(ChatMessage, User.name)
            .join(
                User,
                User.id == ChatMessage.user_id,
            )
            .where(
                ChatMessage.match_id == match_id,
                ChatMessage.moderation_status == "approved",
            )
            .order_by(
                ChatMessage.created_at.desc(),
                ChatMessage.id.desc(),
            )
            .limit(limit)
        )

        rows = result.all()

        messages = [
            ChatMessageResponse(
                id=message.id,
                matchId=message.match_id,
                userId=message.user_id,
                name=name,
                text=message.text,
                createdAt=message.created_at,
            )
            for message, name in reversed(rows)
        ]

        return ChatHistoryResponse(
            matchId=match_id,
            messages=messages,
        )