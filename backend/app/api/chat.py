from pathlib import Path

from fastapi import APIRouter

from app.rag.answer import answer_question
from app.schemas.chat import ChatRequest, ChatResponse, Source


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    result = answer_question(
        question=request.message,
    )

    sources = [
        Source(
            source_file=Path(reference["source_file"]).name,
            page=reference.get("page"),
        )
        for reference in result.get("references", [])
    ]

    return ChatResponse(
        answer=result["answer"],
        sources=sources,
    )