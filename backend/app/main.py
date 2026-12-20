from fastapi import FastAPI

from app.api.chat import router as chat_router
from app.api.feedback import router as feedback_router
from app.api.health import router as health_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.middleware import request_logging_middleware

logger = configure_logging()


app = FastAPI(
    title=f"{settings.app_name} API",
    description="Conversational AI API for George Penny's professional experience.",
    version="0.1.0",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)


app.middleware("http")(request_logging_middleware)


app.include_router(
    health_router,
    prefix="/api",
)

app.include_router(
    chat_router,
    prefix="/api",
)

app.include_router(
    feedback_router,
    prefix="/api",
)

logger.info("application_initialised")
