from functools import lru_cache
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine

from app.db.connection import create_database_engine
from app.db.models import feedback, interactions, sessions


class SessionNotFoundError(Exception):
    pass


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
    session_id: UUID | None = None,
) -> tuple[UUID, UUID]:

    engine = get_engine()

    with engine.begin() as connection:
        if session_id is None:
            session_id = connection.execute(
                sessions.insert()
                .values(storage_consent=storage_consent)
                .returning(sessions.c.session_id)
            ).scalar_one()

        else:
            existing_consent = connection.execute(
                update(sessions)
                .where(sessions.c.session_id == session_id)
                .values(last_active_at=func.now())
                .returning(sessions.c.storage_consent)
            ).scalar_one_or_none()

            if existing_consent is None:
                raise SessionNotFoundError()

            storage_consent = existing_consent and storage_consent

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


def save_feedback(
    *,
    session_id: UUID,
    interaction_id: UUID,
    rating: int,
) -> bool:

    engine = get_engine()

    with engine.begin() as connection:
        existing_interaction = connection.execute(
            select(interactions.c.interaction_id)
            .where(
                interactions.c.interaction_id == interaction_id,
                interactions.c.session_id == session_id,
            )
            .with_for_update()
        ).scalar_one_or_none()

        if existing_interaction is None:
            return False

        statement = insert(feedback).values(
            interaction_id=interaction_id,
            rating=rating,
        )

        statement = statement.on_conflict_do_update(
            index_elements=[feedback.c.interaction_id],
            set_={"rating": rating},
        )

        connection.execute(statement)

    return True
