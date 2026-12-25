from fastapi import APIRouter

from app.core.dependencies import CurrentUser

from app.schemas.ask import (
    AskRequest,
    AskResponse,
)

from app.services.ask_service import ask_match


router = APIRouter(
    prefix="/api/matches",
    tags=["Ask the Match"],
)


@router.post(
    "/{match_id}/ask",
    response_model=AskResponse,
    status_code=200,
)
async def ask_match_question(
    match_id: str,
    payload: AskRequest,
    current_user: CurrentUser,
) -> AskResponse:

    answer = await ask_match(
        match_id=match_id,
        question=payload.question,
    )

    return AskResponse(
        answer=answer,
    )