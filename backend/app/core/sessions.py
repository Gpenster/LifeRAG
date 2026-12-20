from uuid import UUID

from fastapi import HTTPException
from itsdangerous import BadSignature, URLSafeTimedSerializer

from app.core.config import settings


def get_serializer() -> URLSafeTimedSerializer:
    if not settings.session_secret:
        raise RuntimeError("Session secret is missing")

    return URLSafeTimedSerializer(
        settings.session_secret.get_secret_value(),
        salt="liferag-conversation",
    )


def create_session_token(session_id: UUID) -> str:
    return get_serializer().dumps(str(session_id))


def validate_session_token(token: str) -> UUID:
    try:
        session_id = get_serializer().loads(
            token,
            max_age=86400,
        )

        return UUID(session_id)

    except (BadSignature, ValueError) as exc:
        raise HTTPException(
            status_code=403,
            detail="Invalid or expired conversation session.",
        ) from exc
