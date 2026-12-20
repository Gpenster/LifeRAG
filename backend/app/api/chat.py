import logging
from pathlib import Path
from time import perf_counter
from uuid import UUID

from fastapi import APIRouter, Request
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.interactions import save_interaction
from app.rag.answer import answer_question
from app.schemas.chat import ChatRequest, ChatResponse, Source

logger = logging.getLogger("liferag")

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    request: Request,
) -> ChatResponse:

    start_time = perf_counter()

    request_id = UUID(request.state.request_id)

    if settings.mock_chat and not settings.is_production:
        result = {
            "answer": (
                "Development preview: George has experience "
                "in credit risk, data science and applied AI."
            ),
            "references": [
                {
                    "source_file": "demo.md",
                    "page": None,
                }
            ],
        }

        model = "mock-model"

    else:
        result = answer_question(
            question=payload.message,
        )

        model = settings.openai_model

    sources = [
        Source(
            source_file=Path(reference["source_file"]).name,
            page=reference.get("page"),
        )
        for reference in result.get("references", [])
    ]

    latency_ms = round((perf_counter() - start_time) * 1000)

    session_id = None
    interaction_id = None

    if settings.database_enabled:
        try:
            session_id, interaction_id = save_interaction(
                request_id=request_id,
                question=payload.message,
                answer=result["answer"],
                model=model,
                latency_ms=latency_ms,
                sources=[source.model_dump() for source in sources],
                storage_consent=payload.storage_consent,
            )

        except SQLAlchemyError as exc:
            logger.error(
                "interaction_storage_failed",
                extra={
                    "request_id": request.state.request_id,
                    "error_type": type(exc).__name__,
                },
            )

    return ChatResponse(
        answer=result["answer"],
        sources=sources,
        session_id=session_id,
        interaction_id=interaction_id,
    )
