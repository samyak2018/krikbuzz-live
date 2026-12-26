
from datetime import datetime

from pydantic import BaseModel

from typing import Literal


class TeamResponse(BaseModel):
    id: int
    name: str
    shortName: str
    logoUrl: str | None = None


class InningsResponse(BaseModel):
    innings: int
    battingTeamId: int
    bowlingTeamId: int
    totalRuns: int
    wickets: int
    legalBalls: int
    extras: int
    overs: str
    runRate: float
    target: int | None = None
    isCompleted: bool


class MatchResponse(BaseModel):
    id: str
    title: str
    venue: str | None = None
    format: str
    status: str

    teamA: TeamResponse
    teamB: TeamResponse

    oversPerInnings: int
    lastSeq: int
    cycle: int
    isDemo: bool

    currentInnings: InningsResponse | None = None


class BallResponse(BaseModel):
    type: str = "ball"

    matchId: str
    seq: int
    cycle: int

    innings: int
    over: int
    delivery: int

    batterId: int
    nonStrikerId: int
    bowlerId: int

    runs: int
    runsBatter: int
    runsExtras: int

    extraType: str
    isLegal: bool
    isWicket: bool
    freeHit: bool

    totalRuns: int
    wickets: int
    legalBalls: int
    overs: str
    runRate: float

    target: int | None = None

    battingTeamId: int
    bowlingTeamId: int

    overCompleted: bool
    inningsCompleted: bool
    matchCompleted: bool

    commentary: str | None = None
    commentaryStatus: Literal[
    "pending",
    "generated",
    "fallback",
    "failed",
] = "pending"

    timestamp: datetime


class MatchListResponse(BaseModel):
    matches: list[MatchResponse]


class BallHistoryResponse(BaseModel):
    balls: list[BallResponse]
