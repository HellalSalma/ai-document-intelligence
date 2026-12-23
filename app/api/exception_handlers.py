from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    LLMAuthenticationError,
    LLMConnectionError,
    LLMError,
    LLMIncompleteResponseError,
    LLMInvalidResponseError,
    LLMProviderError,
    LLMRateLimitError,
    LLMRefusalError,
    LLMTimeoutError,
    PDFExtractionError,
    TokenLimitExceededError,
)

LLM_STATUS_CODES: dict[type[LLMError], int] = {
    LLMConnectionError: status.HTTP_503_SERVICE_UNAVAILABLE,
    LLMTimeoutError: status.HTTP_504_GATEWAY_TIMEOUT,
    LLMRateLimitError: status.HTTP_503_SERVICE_UNAVAILABLE,
    LLMAuthenticationError: status.HTTP_500_INTERNAL_SERVER_ERROR,
    LLMProviderError: status.HTTP_502_BAD_GATEWAY,
    LLMIncompleteResponseError: status.HTTP_502_BAD_GATEWAY,
    LLMRefusalError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    LLMInvalidResponseError: status.HTTP_502_BAD_GATEWAY,
}


async def pdf_extraction_error_handler(
    request: Request,
    exc: PDFExtractionError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": str(exc)},
    )


async def token_limit_error_handler(
    request: Request,
    exc: TokenLimitExceededError,
) -> JSONResponse:
    return JSONResponse(
        status_code=413,
        content={"detail": str(exc)},
    )


async def llm_error_handler(
    request: Request,
    exc: LLMError,
) -> JSONResponse:
    status_code = LLM_STATUS_CODES.get(
        type(exc),
        status.HTTP_502_BAD_GATEWAY,
    )

    if isinstance(exc, LLMAuthenticationError):
        detail = "The analysis service is unavailable."
    else:
        detail = str(exc)

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        PDFExtractionError,
        pdf_extraction_error_handler,
    )

    app.add_exception_handler(
        TokenLimitExceededError,
        token_limit_error_handler,
    )

    app.add_exception_handler(
        LLMError,
        llm_error_handler,
    )
