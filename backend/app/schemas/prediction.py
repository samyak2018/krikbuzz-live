from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


PredictionBucket = Literal["0-5", "6-10", "11+"]


class PredictionRequest(BaseModel):
    innings: int = Field(ge=1, le=2)
    over: int = Field(ge=1)
    bucket: PredictionBucket


class PredictionResponse(BaseModel):
    id: int
    matchId: str
    innings: int
    over: int
    cycle: int
    bucket: PredictionBucket
    status: Literal["pending", "scored", "cancelled"]
    actualBucket: PredictionBucket | None = None
    points: int | None = None
    createdAt: datetime


class LeaderboardEntry(BaseModel):
    rank: int
    userId: UUID
    name: str
    points: int
    totalPredictions: int
    correctPredictions: int


class LeaderboardResponse(BaseModel):
    matchId: str
    leaderboard: list[LeaderboardEntry]