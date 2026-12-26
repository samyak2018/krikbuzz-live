
from sqlalchemy import select
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.match import Match
from app.models.team import Team
from app.models.innings import Innings
from app.models.ball import Ball

from app.schemas.match import (
    TeamResponse,
    InningsResponse,
    MatchResponse,
    BallResponse,
)

from app.services.cricket_engine import (
    format_overs,
    calculate_run_rate,
)


# =====================================================
# TEAM RESPONSE
# =====================================================

def build_team_response(team: Team) -> TeamResponse:
    return TeamResponse(
        id=team.id,
        name=team.name,
        shortName=team.short_name,
        logoUrl=team.logo_url,
    )


# =====================================================
# INNINGS RESPONSE
# =====================================================

def build_innings_response(
    innings: Innings | None,
) -> InningsResponse | None:

    if innings is None:
        return None

    return InningsResponse(
        innings=innings.innings_number,
        battingTeamId=innings.batting_team_id,
        bowlingTeamId=innings.bowling_team_id,
        totalRuns=innings.total_runs,
        wickets=innings.wickets,
        legalBalls=innings.legal_balls,
        extras=innings.extras,
        overs=format_overs(innings.legal_balls),
        runRate=calculate_run_rate(
            innings.total_runs,
            innings.legal_balls,
        ),
        target=innings.target_runs,
        isCompleted=innings.is_completed,
    )


# =====================================================
# MATCH RESPONSE
# =====================================================

def build_match_response(
    match,
    team_a,
    team_b,
    innings,
) -> MatchResponse:

    return MatchResponse(
        id=match.id,
        title=match.title,
        venue=match.venue,
        format=match.match_format,
        status=match.status,
        teamA=build_team_response(team_a),
        teamB=build_team_response(team_b),
        oversPerInnings=match.overs_per_innings,
        lastSeq=match.last_seq,
        cycle=match.cycle_number,
        isDemo=match.is_demo,
        currentInnings=build_innings_response(
            innings
        ),
    )


# =====================================================
# OPTIMIZED MATCH QUERY
# =====================================================

def build_match_query():

    team_a = aliased(Team)
    team_b = aliased(Team)

    latest_innings_id = (
        select(Innings.id)
        .where(
            Innings.match_id == Match.id,
            Innings.cycle_number == Match.cycle_number,
        )
        .order_by(
            Innings.innings_number.desc()
        )
        .limit(1)
        .correlate(Match)
        .scalar_subquery()
    )

    query = (
        select(
            Match,
            team_a,
            team_b,
            Innings,
        )
        .join(
            team_a,
            Match.team_a_id == team_a.id,
        )
        .join(
            team_b,
            Match.team_b_id == team_b.id,
        )
        .outerjoin(
            Innings,
            Innings.id == latest_innings_id,
        )
    )

    return query


# =====================================================
# GET ALL MATCHES
# =====================================================

async def get_matches(
    db: AsyncSession,
) -> list[MatchResponse]:

    query = build_match_query().order_by(
        Match.is_demo.desc(),
        Match.created_at.desc(),
    )

    result = await db.execute(query)

    return [
        build_match_response(
            match,
            team_a,
            team_b,
            innings,
        )
        for match, team_a, team_b, innings
        in result.all()
    ]


# =====================================================
# GET SINGLE MATCH
# =====================================================

async def get_match_by_id(
    db: AsyncSession,
    match_id: str,
) -> MatchResponse | None:

    query = build_match_query().where(
        Match.id == match_id
    )

    result = await db.execute(query)

    row = result.one_or_none()

    if row is None:
        return None

    match, team_a, team_b, innings = row

    return build_match_response(
        match,
        team_a,
        team_b,
        innings,
    )


# =====================================================
# MATCH EXISTENCE CHECK
# =====================================================

async def match_exists(
    db: AsyncSession,
    match_id: str,
) -> bool:

    result = await db.execute(
        select(Match.id).where(
            Match.id == match_id
        )
    )

    return result.scalar_one_or_none() is not None


# =====================================================
# BALL HISTORY AND SEQUENCE REPLAY
# =====================================================

async def get_match_balls(
    db: AsyncSession,
    match_id: str,
    since: int = 0,
) -> list[BallResponse]:

    query = (
        select(
            Ball.score_snapshot,
            Ball.commentary,
            Ball.commentary_status,
        )
        .where(
            Ball.match_id == match_id,
            Ball.seq > since,
        )
        .order_by(Ball.seq.asc())
    )

    result = await db.execute(query)

    balls = []

    for snapshot, commentary, commentary_status in result.all():

        payload = dict(snapshot)

        payload["commentary"] = commentary
        payload["commentaryStatus"] = commentary_status

        balls.append(
            BallResponse.model_validate(payload)
        )

    return balls