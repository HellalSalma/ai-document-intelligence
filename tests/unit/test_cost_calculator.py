import pytest

from app.schemas.analysis_metrics import TokenUsage
from app.services.cost_calculator import calculate_cost


@pytest.mark.parametrize(
    "model",
    [
        "gpt-5.4-mini",
        "gpt-5.4-mini-2026-03-17",
    ],
)
def test_cost_without_cached_tokens(model):
    usage = TokenUsage(
        input_tokens=3000,
        output_tokens=500,
        total_tokens=3500,
        cached_tokens=0,
        reasoning_tokens=0,
    )

    assert calculate_cost(
        model=model,
        usage=usage,
    ) == pytest.approx(0.0045)


def test_cost_with_cached_tokens():
    usage = TokenUsage(
        input_tokens=3000,
        output_tokens=500,
        total_tokens=3500,
        cached_tokens=1000,
        reasoning_tokens=100,
    )

    assert calculate_cost(
        model="gpt-5.4-mini",
        usage=usage,
    ) == pytest.approx(0.003825)


def test_unknown_model(token_usage):
    result = calculate_cost(
        model="unknown-model",
        usage=token_usage,
    )

    assert result is None


def test_zero_token_usage():
    usage = TokenUsage(
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        cached_tokens=0,
        reasoning_tokens=0,
    )

    assert (
        calculate_cost(
            model="gpt-5.4-mini",
            usage=usage,
        )
        == 0.0
    )


def test_reasoning_tokens_are_not_billed_twice(token_usage):
    reasoning_usage = token_usage.model_copy(update={"reasoning_tokens": 100})

    original_cost = calculate_cost(
        model="gpt-5.4-mini",
        usage=token_usage,
    )

    reasoning_cost = calculate_cost(
        model="gpt-5.4-mini",
        usage=reasoning_usage,
    )

    assert reasoning_cost == pytest.approx(original_cost)
