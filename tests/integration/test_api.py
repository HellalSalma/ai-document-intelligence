from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_document_analyzer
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
    TokenLimitExceededError,
)
from app.main import app
from app.services.validation import MAX_FILE_SIZE


@pytest.fixture
def mock_analyzer(expected_result):
    analyzer = Mock()

    analyzer.analyze_document = AsyncMock(
        return_value=expected_result,
    )

    return analyzer


@pytest.fixture
def client(mock_analyzer):
    previous_overrides = app.dependency_overrides.copy()

    app.dependency_overrides[get_document_analyzer] = lambda: mock_analyzer

    mock_client = AsyncMock()

    mock_client.__aenter__.return_value = mock_client

    try:
        with (
            patch(
                "app.main.create_openai_client",
                return_value=mock_client,
            ),
            TestClient(app) as test_client,
        ):
            yield test_client

    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


def post_pdf(
    client,
    pdf_bytes,
    endpoint="/documents/analyze",
    filename="invoice.pdf",
    content_type="application/pdf",
):
    return client.post(
        endpoint,
        files={
            "file": (
                filename,
                pdf_bytes,
                content_type,
            )
        },
    )


@pytest.mark.parametrize(
    "endpoint",
    ["/", "/health", "/info"],
)
def test_public_endpoints(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 200


def test_health_response(client):
    response = client.get("/health")

    assert response.json() == {"status": "ok"}


def test_info_response(client):
    response = client.get("/info")

    assert response.json()["name"] == app.title
    assert response.json()["version"] == app.version


def test_upload_pdf(
    client,
    pdf_bytes,
    mock_analyzer,
):
    response = post_pdf(
        client,
        pdf_bytes,
        endpoint="/documents/upload",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "invoice.pdf"
    assert data["extraction"]["page_count"] == 1

    assert "500 EUR" in (data["extraction"]["pages"][0]["text"])

    mock_analyzer.analyze_document.assert_not_called()


def test_analyze_pdf(
    client,
    pdf_bytes,
    mock_analyzer,
):
    response = post_pdf(client, pdf_bytes)

    assert response.status_code == 200

    data = response.json()

    assert data["document"]["filename"] == "invoice.pdf"
    assert data["document"]["page_count"] == 1
    assert data["document"]["size_bytes"] == len(pdf_bytes)
    assert data["document"]["total_characters"] > 0

    assert data["analysis"]["document_type"] == "invoice"
    assert data["metrics"]["usage"]["total_tokens"] == 1450

    assert data["metrics"]["estimated_cost_usd"] == (pytest.approx(0.002025))

    mock_analyzer.analyze_document.assert_awaited_once()

    extracted_text = mock_analyzer.analyze_document.call_args.args[0]

    assert "500 EUR" in extracted_text


def test_multiple_pages(
    client,
    pdf_factory,
    mock_analyzer,
):
    pdf = pdf_factory(
        pages=[
            "Invoice INV-001",
            "Total due: 500 EUR",
        ],
    )

    response = post_pdf(client, pdf)

    assert response.status_code == 200
    assert response.json()["document"]["page_count"] == 2

    extracted_text = mock_analyzer.analyze_document.call_args.args[0]

    assert "Invoice INV-001" in extracted_text
    assert "Total due: 500 EUR" in extracted_text


@pytest.mark.parametrize(
    "endpoint",
    [
        "/documents/upload",
        "/documents/analyze",
    ],
)
@pytest.mark.parametrize(
    "filename,content_type,content,expected_status",
    [
        (
            "document.txt",
            "text/plain",
            b"Hello",
            415,
        ),
        (
            "document.pdf",
            "application/pdf",
            b"",
            400,
        ),
        (
            "document.pdf",
            "application/pdf",
            b"Invalid signature",
            415,
        ),
        (
            "document.pdf",
            "application/pdf",
            b"%PDF-1.7\nInvalid PDF content.",
            422,
        ),
    ],
)
def test_invalid_documents(
    client,
    mock_analyzer,
    endpoint,
    filename,
    content_type,
    content,
    expected_status,
):
    response = post_pdf(
        client,
        content,
        endpoint=endpoint,
        filename=filename,
        content_type=content_type,
    )

    assert response.status_code == expected_status
    assert "detail" in response.json()

    mock_analyzer.analyze_document.assert_not_called()


def test_pdf_without_text(
    client,
    pdf_factory,
    mock_analyzer,
):
    response = post_pdf(
        client,
        pdf_factory(),
    )

    assert response.status_code == 422

    mock_analyzer.analyze_document.assert_not_called()


def test_missing_file(client, mock_analyzer):
    response = client.post("/documents/analyze")

    assert response.status_code == 422

    mock_analyzer.analyze_document.assert_not_called()


def test_file_size_limit(client, mock_analyzer):
    content = b"%PDF-" + b"x" * MAX_FILE_SIZE

    response = post_pdf(client, content)

    assert response.status_code == 413

    mock_analyzer.analyze_document.assert_not_called()


@pytest.mark.parametrize(
    "exception_class,expected_status",
    [
        (TokenLimitExceededError, 413),
        (LLMConnectionError, 503),
        (LLMTimeoutError, 504),
        (LLMRateLimitError, 503),
        (LLMAuthenticationError, 500),
        (LLMProviderError, 502),
        (LLMIncompleteResponseError, 502),
        (LLMRefusalError, 422),
        (LLMInvalidResponseError, 502),
        (LLMError, 502),
    ],
)
def test_error_mapping(
    client,
    pdf_bytes,
    mock_analyzer,
    exception_class,
    expected_status,
):
    mock_analyzer.analyze_document.side_effect = exception_class("Simulated error")

    response = post_pdf(client, pdf_bytes)

    assert response.status_code == expected_status
    assert "detail" in response.json()


def test_authentication_details_are_hidden(
    client,
    pdf_bytes,
    mock_analyzer,
):
    mock_analyzer.analyze_document.side_effect = LLMAuthenticationError(
        "Confidential provider configuration"
    )

    response = post_pdf(client, pdf_bytes)

    assert response.status_code == 500

    assert response.json()["detail"] == ("The analysis service is unavailable.")


def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert "/documents/analyze" in schema["paths"]
    assert "/documents/upload" in schema["paths"]

    operation = schema["paths"]["/documents/analyze"]["post"]

    assert "200" in operation["responses"]
    assert "413" in operation["responses"]
    assert "504" in operation["responses"]


def test_client_lifecycle():
    mock_client = AsyncMock()

    mock_client.__aenter__.return_value = mock_client

    with patch(
        "app.main.create_openai_client",
        return_value=mock_client,
    ) as factory:
        with TestClient(app) as client:
            client.get("/health")
            client.get("/info")

            factory.assert_called_once()

            assert app.state.openai_client is mock_client

            mock_client.__aenter__.assert_awaited_once()
            mock_client.__aexit__.assert_not_called()

        mock_client.__aexit__.assert_awaited_once()


def test_complete_pipeline_with_mocked_provider(
    pdf_bytes,
    mock_openai_client,
    monkeypatch,
):
    from app.core.config import get_settings

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4-mini")
    monkeypatch.setenv("OPENAI_MAX_INPUT_TOKENS", "20000")
    monkeypatch.setenv("OPENAI_MAX_OUTPUT_TOKENS", "1500")

    get_settings.cache_clear()

    mock_openai_client.__aenter__ = AsyncMock(
        return_value=mock_openai_client,
    )

    mock_openai_client.__aexit__ = AsyncMock(
        return_value=False,
    )

    # Use a context-manager mock for the application lifespan.
    context_client = AsyncMock()

    context_client.__aenter__.return_value = mock_openai_client

    try:
        with (
            patch(
                "app.main.create_openai_client",
                return_value=context_client,
            ),
            TestClient(app) as client,
        ):
            first = post_pdf(client, pdf_bytes)
            second = post_pdf(client, pdf_bytes)

            assert first.status_code == 200
            assert second.status_code == 200

            assert first.json()["analysis"]["document_type"] == "invoice"

            assert mock_openai_client.responses.parse.await_count == 2

    finally:
        get_settings.cache_clear()
