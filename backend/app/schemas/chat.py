from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    message: str = Field(
        min_length=1,
        max_length=1500,
    )

    storage_consent: bool = False


class Source(BaseModel):
    source_file: str
    page: int | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    session_id: UUID | None = None
    interaction_id: UUID | None = None
