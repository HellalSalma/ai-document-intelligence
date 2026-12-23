from openai import AsyncOpenAI

from app.core.config import get_settings


def create_openai_client() -> AsyncOpenAI:
    settings = get_settings()

    return AsyncOpenAI(
        api_key=settings.openai_api_key.get_secret_value(),
        timeout=settings.openai_timeout,
        max_retries=settings.openai_max_retries,
    )
