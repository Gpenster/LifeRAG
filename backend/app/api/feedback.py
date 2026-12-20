from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.sessions import validate_session_token
from app.db.interactions import save_feedback

router = APIRouter(
    prefix="/feedback",
    tags=["Feedback"],
)


class FeedbackRequest(BaseModel):
    interaction_id: UUID
    session_token: str = Field(min_length=1, max_length=512)
    rating: Literal[-1, 1]


@router.post("")
def submit_feedback(payload: FeedbackRequest):

    if not settings.database_enabled:
        raise HTTPException(
            status_code=503,
            detail="Feedback is temporarily unavailable.",
        )

    session_id = validate_session_token(payload.session_token)

    saved = save_feedback(
        session_id=session_id,
        interaction_id=payload.interaction_id,
        rating=payload.rating,
    )

    if not saved:
        raise HTTPException(
            status_code=404,
            detail="Interaction not found.",
        )

    return {"status": "saved"}
