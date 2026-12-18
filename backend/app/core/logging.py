import json
import logging
import sys
from datetime import UTC, datetime

from app.core.config import settings


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.fromtimestamp(
            record.created,
            tz=UTC,
        )

        log_entry = {
            "timestamp": timestamp.isoformat(),
            "level": record.levelname,
            "environment": settings.app_env,
            "logger": record.name,
            "event": record.getMessage(),
        }

        allowed_fields = (
            "request_id",
            "method",
            "path",
            "status_code",
            "duration_ms",
            "error_type",
        )

        for field in allowed_fields:
            if hasattr(record, field):
                log_entry[field] = getattr(record, field)

        return json.dumps(log_entry)


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("liferag")

    logger.setLevel(settings.log_level)

    logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    logger.addHandler(handler)

    logger.propagate = False

    return logger
