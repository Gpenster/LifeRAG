from functools import lru_cache
from uuid import UUID

from sqlalchemy.engine import Engine

from app.db.connection import create_database_engine
from app.db.models import interactions, sessions


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    return create_database_engine()


def save_interaction(
    *,
    request_id: UUID,
    question: str,
    answer: str,
    model: str,
    latency_ms: int,
    sources: list[dict],
    storage_consent: bool,
) -> tuple[UUID, UUID]:

    engine = get_engine()

    with engine.begin() as connection:
        session_id = connection.execute(
            sessions.insert()
            .values(
                storage_consent=storage_consent,
            )
            .returning(sessions.c.session_id)
        ).scalar_one()

        interaction_id = connection.execute(
            interactions.insert()
            .values(
                session_id=session_id,
                request_id=request_id,
                question=question if storage_consent else None,
                answer=answer if storage_consent else None,
                model=model,
                latency_ms=latency_ms,
                sources=sources if storage_consent else None,
                successful=True,
            )
            .returning(interactions.c.interaction_id)
        ).scalar_one()

    return session_id, interaction_id
