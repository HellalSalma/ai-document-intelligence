from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.exception_handlers import register_exception_handlers
from app.api.routes.documents import router as documents_router
from app.clients.openai_client import create_openai_client
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()

    async with create_openai_client() as client:
        app.state.openai_client = client

        yield


app = FastAPI(
    title="AI Document Intelligence",
    description=(
        "An AI-powered API for PDF text extraction and structured document analysis."
    ),
    version="0.1.0",
    lifespan=lifespan,
    debug=False,
)


register_exception_handlers(app)

app.include_router(documents_router)


@app.get("/")
async def root() -> dict:
    return {
        "message": "Welcome to AI Document Intelligence",
    }


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
    }


@app.get("/info")
async def info() -> dict:
    return {
        "name": app.title,
        "version": app.version,
    }
