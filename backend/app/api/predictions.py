from fastapi import APIRouter, HTTPException, status

from app.core.dependencies import CurrentUser

from app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
    LeaderboardResponse,
)

from app.services.prediction_service import (
    submit_prediction,
    get_leaderboard,
    get_prediction_availability,
    get_user_predictions,
)

router = APIRouter(
    prefix="/api/matches",
    tags=["Predictions"],
)

@router.post(
    "/{match_id}/predictions",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_prediction(
    match_id: str,
    request: PredictionRequest,
    current_user: CurrentUser,
):
    if current_user.role != "fan":
        raise HTTPException(
            status_code=403,
            detail="Only fans can submit predictions",
        )

    return await submit_prediction(
        match_id=match_id,
        user_id=current_user.id,
        request=request,
    )

@router.get("/{match_id}/predictions/availability")
async def prediction_availability(match_id: str):

    return await get_prediction_availability(
        match_id
    )

@router.get(
    "/{match_id}/predictions/me",
    response_model=list[PredictionResponse],
)
async def personal_predictions(
    match_id: str,
    current_user: CurrentUser,
):
    return await get_user_predictions(
        match_id=match_id,
        user_id=current_user.id,
    )

@router.get(
    "/{match_id}/leaderboard",
    response_model=LeaderboardResponse,
)
async def leaderboard(match_id: str):

    return await get_leaderboard(
        match_id=match_id,
    )