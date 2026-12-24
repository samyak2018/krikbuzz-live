from fastapi import APIRouter, HTTPException, Query, status

from app.core.dependencies import CurrentUser

from app.schemas.chat import (
    ChatRequest,
    ChatMessageResponse,
    ChatHistoryResponse,
)

from app.services.chat_service import (
    send_chat_message,
    get_chat_history,
)


router = APIRouter(
    prefix="/api/matches",
    tags=["Fan Chat"],
)


@router.post(
    "/{match_id}/chat",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_chat_message(
    match_id: str,
    request: ChatRequest,
    current_user: CurrentUser,
):

    if current_user.role != "fan":

        raise HTTPException(
            status_code=403,
            detail="Only fans can send chat messages",
        )

    return await send_chat_message(
        match_id=match_id,
        user=current_user,
        text=request.text,
    )


@router.get(
    "/{match_id}/chat",
    response_model=ChatHistoryResponse,
)
async def chat_history(
    match_id: str,
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
):

    return await get_chat_history(
        match_id=match_id,
        limit=limit,
    )