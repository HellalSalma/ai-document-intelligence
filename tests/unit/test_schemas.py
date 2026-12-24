import pytest
from pydantic import ValidationError

from app.schemas.analysis_metrics import TokenUsage
from app.schemas.document_analysis import (
    DocumentAnalysis,
    FinancialAmount,
)


@pytest.mark.parametrize(
    "category",
    [
        "invoice",
        "contract",
        "resume",
        "receipt",
        "report",
        "other",
    ],
)
def test_valid_document_categories(
    expected_analysis,
    category,
):
    data = expected_analysis.model_dump()
    data["document_type"] = category

    result = DocumentAnalysis.model_validate(data)

    assert result.document_type == category


def test_invalid_document_category(expected_analysis):
    data = expected_analysis.model_dump()
    data["document_type"] = "unknown"

    with pytest.raises(ValidationError):
        DocumentAnalysis.model_validate(data)


def test_extra_fields_are_rejected(expected_analysis):
    data = expected_analysis.model_dump()
    data["unexpected_field"] = "unexpected value"

    with pytest.raises(ValidationError):
        DocumentAnalysis.model_validate(data)


def test_missing_required_field(expected_analysis):
    data = expected_analysis.model_dump()
    del data["summary"]

    with pytest.raises(ValidationError):
        DocumentAnalysis.model_validate(data)


def test_nullable_fields(expected_analysis):
    data = expected_analysis.model_dump()
    data["summary"] = None

    result = DocumentAnalysis.model_validate(data)

    assert result.summary is None


def test_financial_amount_strict_validation():
    with pytest.raises(ValidationError):
        FinancialAmount(
            amount="500",
            currency="EUR",
            description="Total due",
        )


@pytest.mark.parametrize(
    "overrides",
    [
        {"cached_tokens": 1201},
        {"reasoning_tokens": 251},
        {"total_tokens": 999},
        {"input_tokens": -1},
        {"output_tokens": -1},
        {"cached_tokens": -1},
        {"reasoning_tokens": -1},
    ],
)
def test_invalid_token_usage(token_usage, overrides):
    data = token_usage.model_dump()
    data.update(overrides)

    with pytest.raises(ValidationError):
        TokenUsage.model_validate(data)
