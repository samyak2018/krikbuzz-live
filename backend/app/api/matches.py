
from fastapi import APIRouter, HTTPException, Query, status

from app.core.dependencies import (
    DatabaseSession,
    AdminUser,
)

from app.schemas.match import (
    MatchResponse,
    MatchListResponse,
    BallResponse,
    BallHistoryResponse,
)

from app.services.match_service import (
    get_matches,
    get_match_by_id,
    get_match_balls,
    match_exists,
)

from app.services.live_service import simulate_and_broadcast

from app.services.cached_statistics_service import (
    get_cached_match_statistics,
)


router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"],
)


# =====================================================
# GET ALL MATCHES
# =====================================================

@router.get(
    "",
    response_model=MatchListResponse,
)
async def list_matches(db: DatabaseSession):

    matches = await get_matches(db)

    return MatchListResponse(
        matches=matches,
    )


# =====================================================
# GET MATCH DETAILS
# =====================================================

@router.get(
    "/{match_id}",
    response_model=MatchResponse,
)
async def match_details(
    match_id: str,
    db: DatabaseSession,
):

    match = await get_match_by_id(
        db, match_id
    )

    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )

    return match


# =====================================================
# GET BALL HISTORY
# =====================================================

@router.get(
    "/{match_id}/balls",
    response_model=BallHistoryResponse,
)
async def match_ball_history(
    match_id: str,
    db: DatabaseSession,
    since: int = Query(default=0, ge=0),
):

    exists = await match_exists(
        db, match_id
    )

    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )

    balls = await get_match_balls(
        db=db,
        match_id=match_id,
        since=since,
    )

    return BallHistoryResponse(
        balls=balls,
    )


# =====================================================
# ADMIN-ONLY MANUAL SIMULATION
# =====================================================

@router.post(
    "/{match_id}/simulate",
    response_model=BallResponse,
)
async def simulate_match_ball(
    match_id: str,
    admin: AdminUser,
):

    try:
      ball = await simulate_and_broadcast(match_id)

    except ValueError as exc:

        if str(exc) == "Match not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Match not found",
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    # WebSocket broadcasting will be added
    # during the WebSocket integration phase.

    return BallResponse.model_validate(ball)

# =====================================================
# GET LIVE MATCH SCORECARD
# =====================================================

@router.get("/{match_id}/scorecard")
async def match_scorecard(match_id: str):

    statistics = await get_cached_match_statistics(
        match_id
    )

    if statistics is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )

    return statistics