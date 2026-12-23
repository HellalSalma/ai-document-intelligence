import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from openai import (
    APIConnectionError,
    APIError,
    APIResponseValidationError,
    APITimeoutError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
)
from pydantic import ValidationError

from app.core.exceptions import (
    LLMAuthenticationError,
    LLMConnectionError,
    LLMInvalidResponseError,
    LLMProviderError,
    LLMRateLimitError,
    LLMTimeoutError,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def handle_llm_errors(
    timeout: float,
) -> AsyncIterator[None]:
    try:
        async with asyncio.timeout(timeout):
            yield
    except (APITimeoutError, TimeoutError) as exc:
        logger.warning("LLM request timed out.")

        raise LLMTimeoutError("The LLM request timed out.") from exc
    except RateLimitError as exc:
        logger.warning("LLM provider rate or quota limit reached.")

        raise LLMRateLimitError(
            "The LLM provider rate or quota limit was reached."
        ) from exc
    except (AuthenticationError, PermissionDeniedError) as exc:
        logger.error("LLM provider authentication or permission failure.")

        raise LLMAuthenticationError("LLM provider authentication failed.") from exc

    except APIConnectionError as exc:
        logger.warning("LLM provider connection failed.")

        raise LLMConnectionError("Unable to connect to the LLM provider.") from exc

    except (APIResponseValidationError, ValidationError) as exc:
        logger.warning("LLM response validation failed.")

        raise LLMInvalidResponseError("The LLM returned an invalid response.") from exc

    except APIError as exc:
        logger.error(
            "LLM provider error: %s",
            type(exc).__name__,
        )

        raise LLMProviderError("An unexpected LLM provider error occurred.") from exc
