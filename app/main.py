from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import init_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    await init_database()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Enterprise document ingestion and RAG API.",
    lifespan=lifespan,
)

app.include_router(api_router, prefix=settings.api_v1_prefix)
