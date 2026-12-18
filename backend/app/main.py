from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(
    title="LifeRAG API",
    description="Conversational AI API for George Penny's professional experience.",
    version="0.1.0",
)

app.include_router(
    health_router,
    prefix="/api",
)
