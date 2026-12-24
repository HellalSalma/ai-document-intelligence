from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pymupdf
import pytest

from app.core.config import Settings
from app.schemas.analysis_metrics import (
    AnalysisMetrics,
    DocumentAnalysisResult,
    TokenUsage,
)
from app.schemas.document_analysis import (
    DocumentAnalysis,
    Entities,
    FinancialAmount,
)
from app.services.document_analyzer import DocumentAnalyzer


@pytest.fixture
def document_text() -> str:
    return (
        "Invoice INV-001\n"
        "Supplier: ABC Technologies\n"
        "Total due: 500 EUR\n"
        "Payment date: 2026-12-01"
    )


@pytest.fixture
def settings() -> Settings:
    return Settings(
        openai_api_key="test-key",
        openai_model="gpt-5.4-mini",
        openai_max_input_tokens=20_000,
        openai_max_output_tokens=1_500,
        openai_timeout=30.0,
        openai_max_retries=0,
        llm_request_timeout=60.0,
        _env_file=None,
    )


@pytest.fixture
def pdf_factory():
    def create_pdf(
        text: str = "",
        pages: list[str] | None = None,
    ) -> bytes:
        page_contents = pages if pages is not None else [text]

        with pymupdf.open() as document:
            for content in page_contents:
                page = document.new_page()

                if content:
                    page.insert_text((72, 72), content)

            return document.tobytes()

    return create_pdf


@pytest.fixture
def pdf_bytes(pdf_factory, document_text) -> bytes:
    return pdf_factory(document_text)


@pytest.fixture
def expected_analysis() -> DocumentAnalysis:
    return DocumentAnalysis(
        document_type="invoice",
        summary="Invoice with a total due of 500 EUR.",
        key_points=["Total due: 500 EUR"],
        entities=Entities(
            persons=[],
            organizations=["ABC Technologies"],
        ),
        dates=["2026-12-01"],
        financial_amounts=[
            FinancialAmount(
                amount=500.0,
                currency="EUR",
                description="Total due",
            )
        ],
    )


@pytest.fixture
def token_usage() -> TokenUsage:
    return TokenUsage(
        input_tokens=1200,
        output_tokens=250,
        total_tokens=1450,
        cached_tokens=0,
        reasoning_tokens=0,
    )


@pytest.fixture
def expected_result(
    expected_analysis,
    token_usage,
) -> DocumentAnalysisResult:
    return DocumentAnalysisResult(
        analysis=expected_analysis,
        metrics=AnalysisMetrics(
            model="gpt-5.4-mini",
            estimated_input_tokens=1100,
            usage=token_usage,
            estimated_cost_usd=0.002025,
            latency_ms=1500.0,
        ),
    )


@pytest.fixture
def response_factory(expected_analysis):
    def create_response(**overrides):
        values = {
            "status": "completed",
            "model": "gpt-5.4-mini",
            "output": [],
            "output_parsed": expected_analysis,
            "output_text": "invoice",
            "usage": SimpleNamespace(
                input_tokens=1200,
                output_tokens=250,
                total_tokens=1450,
                input_tokens_details=SimpleNamespace(
                    cached_tokens=0,
                ),
                output_tokens_details=SimpleNamespace(
                    reasoning_tokens=0,
                ),
            ),
        }

        values.update(overrides)

        return SimpleNamespace(**values)

    return create_response


@pytest.fixture
def mock_openai_client(response_factory):
    client = Mock()

    client.responses.parse = AsyncMock(
        return_value=response_factory(),
    )

    client.responses.create = AsyncMock(
        return_value=response_factory(),
    )

    return client


@pytest.fixture
def analyzer(mock_openai_client, settings):
    return DocumentAnalyzer(
        client=mock_openai_client,
        settings=settings,
    )
