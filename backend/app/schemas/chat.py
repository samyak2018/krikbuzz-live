from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    text: str = Field(
        min_length=1,
        max_length=500,
    )


class ChatMessageResponse(BaseModel):

    id: int
    matchId: str
    userId: UUID
    name: str
    text: str
    createdAt: datetime


class ChatHistoryResponse(BaseModel):

    matchId: str
    messages: list[ChatMessageResponse]