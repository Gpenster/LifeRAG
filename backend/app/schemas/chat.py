from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HistoryMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=4000,
    )


class ChatRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    message: str = Field(
        min_length=1,
        max_length=1500,
    )

    history: list[HistoryMessage] = Field(
        default_factory=list,
        max_length=6,
    )

    session_token: str | None = Field(
        default=None,
        max_length=512,
    )

    storage_consent: bool = False


class Source(BaseModel):
    source_file: str
    page: int | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    session_id: UUID | None = None
    session_token: str | None = None
    interaction_id: UUID | None = None
