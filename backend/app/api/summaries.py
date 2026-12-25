from fastapi import APIRouter, HTTPException, Query

from sqlalchemy import select

from app.db.session import AsyncSessionLocal

from app.models.match import Match
from app.models.innings import Innings
from app.models.innings_summary import InningsSummary


router = APIRouter(
    prefix="/api/matches",
    tags=["Innings Summaries"],
)


@router.get("/{match_id}/summaries")
async def get_innings_summaries(
    match_id: str,
    cycle: int | None = Query(
        default=None,
        ge=1,
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),
):

    async with AsyncSessionLocal() as db:

        match_result = await db.execute(
            select(Match.id).where(
                Match.id == match_id
            )
        )

        if match_result.scalar_one_or_none() is None:

            raise HTTPException(
                status_code=404,
                detail="Match not found",
            )

        statement = (
            select(
                InningsSummary,
                Innings,
            )
            .join(
                Innings,
                Innings.id
                == InningsSummary.innings_id,
            )
            .where(
                Innings.match_id == match_id,
                Innings.is_completed.is_(True),
                InningsSummary.status.in_(
                    ["generated", "failed"]
                ),
            )
        )

        if cycle is not None:

            statement = statement.where(
                Innings.cycle_number == cycle
            )

        statement = (
            statement
            .order_by(
                Innings.cycle_number.desc(),
                Innings.innings_number.desc(),
            )
            .limit(limit)
        )

        result = await db.execute(statement)

        summaries = []

        for summary, innings in result.all():

            summaries.append(
                {
                    "id": summary.id,
                    "matchId": match_id,
                    "inningsId": innings.id,
                    "cycle": innings.cycle_number,
                    "innings": innings.innings_number,
                    "totalRuns": innings.total_runs,
                    "wickets": innings.wickets,
                    "highlights": summary.highlights,
                    "status": summary.status,
                    "modelName": summary.model_name,
                    "generatedAt": (
                        summary.generated_at.isoformat()
                        if summary.generated_at
                        else None
                    ),
                }
            )

        return {
            "matchId": match_id,
            "summaries": summaries,
        }