import asyncio

import httpx
import pytest
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    InternalServerError,
    PermissionDeniedError,
    RateLimitError,
)
from pydantic import ValidationError

from app.clients.error_handler import handle_llm_errors
from app.core.exceptions import (
    LLMAuthenticationError,
    LLMConnectionError,
    LLMInvalidResponseError,
    LLMProviderError,
    LLMRateLimitError,
    LLMTimeoutError,
)
from app.schemas.document_analysis import DocumentAnalysis


def create_request():
    return httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )


def create_status_error(error_class, status_code):
    response = httpx.Response(
        status_code=status_code,
        request=create_request(),
    )

    return error_class(
        "Simulated provider error",
        response=response,
        body=None,
    )


async def test_successful_request():
    async with handle_llm_errors(timeout=1.0):
        result = "success"

    assert result == "success"


@pytest.mark.parametrize(
    "sdk_error,expected_error",
    [
        (APIConnectionError, LLMConnectionError),
        (APITimeoutError, LLMTimeoutError),
    ],
)
async def test_network_errors(
    sdk_error,
    expected_error,
):
    original_error = sdk_error(
        request=create_request(),
    )

    with pytest.raises(expected_error) as exc_info:
        async with handle_llm_errors(timeout=1.0):
            raise original_error

    assert exc_info.value.__cause__ is original_error


@pytest.mark.parametrize(
    "sdk_error,status_code,expected_error",
    [
        (RateLimitError, 429, LLMRateLimitError),
        (AuthenticationError, 401, LLMAuthenticationError),
        (PermissionDeniedError, 403, LLMAuthenticationError),
        (InternalServerError, 500, LLMProviderError),
    ],
)
async def test_provider_errors(
    sdk_error,
    status_code,
    expected_error,
):
    original_error = create_status_error(
        sdk_error,
        status_code,
    )

    with pytest.raises(expected_error) as exc_info:
        async with handle_llm_errors(timeout=1.0):
            raise original_error

    assert exc_info.value.__cause__ is original_error


async def test_global_timeout():
    with pytest.raises(LLMTimeoutError):
        async with handle_llm_errors(timeout=0.01):
            await asyncio.sleep(1)


async def test_pydantic_validation_error():
    with pytest.raises(LLMInvalidResponseError) as exc_info:
        async with handle_llm_errors(timeout=1.0):
            DocumentAnalysis.model_validate({})

    assert isinstance(
        exc_info.value.__cause__,
        ValidationError,
    )


async def test_unexpected_error_is_not_swallowed():
    with pytest.raises(RuntimeError):
        async with handle_llm_errors(timeout=1.0):
            raise RuntimeError("Unexpected programming error")


async def test_sensitive_data_is_not_logged(caplog):
    secret = "confidential-test-secret"

    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
        headers={"Authorization": f"Bearer {secret}"},
    )

    with pytest.raises(LLMConnectionError):
        async with handle_llm_errors(timeout=1.0):
            raise APIConnectionError(request=request)

    assert secret not in caplog.text
