from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    SmallInteger,
    Table,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB

metadata = MetaData()


sessions = Table(
    "sessions",
    metadata,
    Column(
        "session_id",
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    ),
    Column(
        "last_active_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    ),
    Column(
        "storage_consent",
        Boolean,
        nullable=False,
        server_default=text("false"),
    ),
)


interactions = Table(
    "interactions",
    metadata,
    Column(
        "interaction_id",
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column(
        "session_id",
        Uuid,
        ForeignKey(
            "sessions.session_id",
            ondelete="CASCADE",
        ),
        nullable=False,
    ),
    Column(
        "request_id",
        Uuid,
        nullable=False,
        unique=True,
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    ),
    Column("question", Text),
    Column("answer", Text),
    Column("model", Text),
    Column("latency_ms", Integer),
    Column("input_tokens", Integer),
    Column("output_tokens", Integer),
    Column("sources", JSONB),
    Column("successful", Boolean, nullable=False),
    Column("error_type", Text),
    CheckConstraint(
        "latency_ms >= 0",
        name="ck_interactions_latency",
    ),
    CheckConstraint(
        "input_tokens >= 0",
        name="ck_interactions_input_tokens",
    ),
    CheckConstraint(
        "output_tokens >= 0",
        name="ck_interactions_output_tokens",
    ),
)


feedback = Table(
    "feedback",
    metadata,
    Column(
        "feedback_id",
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column(
        "interaction_id",
        Uuid,
        ForeignKey(
            "interactions.interaction_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
    ),
    Column("rating", SmallInteger, nullable=False),
    Column("comment", Text),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    ),
    CheckConstraint(
        "rating IN (-1, 1)",
        name="ck_feedback_rating",
    ),
)


Index(
    "ix_interactions_session_created",
    interactions.c.session_id,
    interactions.c.created_at,
)

Index(
    "ix_interactions_created_at",
    interactions.c.created_at,
)

Index(
    "ix_sessions_last_active_at",
    sessions.c.last_active_at,
)
