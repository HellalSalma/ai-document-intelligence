from types import SimpleNamespace

import pytest

from app.clients.response_validator import (
    validate_llm_response,
)
from app.core.exceptions import (
    LLMIncompleteResponseError,
    LLMRefusalError,
)


def test_completed_response(response_factory):
    response = response_factory()

    assert validate_llm_response(response) is None


def test_non_message_items_are_ignored(response_factory):
    response = response_factory(
        output=[
            SimpleNamespace(type="reasoning"),
            SimpleNamespace(type="function_call"),
            SimpleNamespace(
                type="message",
                content=[
                    SimpleNamespace(
                        type="output_text",
                        text="Valid analysis",
                    )
                ],
            ),
        ]
    )

    assert validate_llm_response(response) is None


@pytest.mark.parametrize(
    "status",
    [
        "incomplete",
        "failed",
        "cancelled",
        "queued",
        "in_progress",
    ],
)
def test_incomplete_response(response_factory, status):
    response = response_factory(status=status)

    with pytest.raises(LLMIncompleteResponseError):
        validate_llm_response(response)


@pytest.mark.parametrize(
    "status",
    ["completed", "incomplete"],
)
def test_model_refusal(response_factory, status):
    response = response_factory(
        status=status,
        output=[
            SimpleNamespace(
                type="message",
                content=[
                    SimpleNamespace(
                        type="refusal",
                        refusal="Unable to process.",
                    )
                ],
            )
        ],
    )

    with pytest.raises(LLMRefusalError):
        validate_llm_response(response)
