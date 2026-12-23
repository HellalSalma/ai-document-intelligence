from typing import Annotated

from fastapi import Depends, Request
from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.services.document_analyzer import DocumentAnalyzer


def get_openai_client(request: Request) -> AsyncOpenAI:
    return request.app.state.openai_client


def get_document_analyzer(
    client: Annotated[
        AsyncOpenAI,
        Depends(get_openai_client),
    ],
    settings: Annotated[
        Settings,
        Depends(get_settings),
    ],
) -> DocumentAnalyzer:
    return DocumentAnalyzer(client=client, settings=settings)
