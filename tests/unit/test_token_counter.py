from unittest.mock import Mock, patch

import pytest

from app.services.token_counter import (
    count_tokens,
    get_encoding,
)


@pytest.mark.parametrize(
    "text",
    [
        "Hello world",
        "Bonjour le monde",
        "Invoice total: 500 EUR",
        "こんにちは",
        "<|endoftext|>",
    ],
)
def test_count_tokens(text):
    result = count_tokens(
        text=text,
        model="gpt-5.4-mini",
    )

    assert isinstance(result, int)
    assert result > 0


def test_empty_text():
    assert (
        count_tokens(
            text="",
            model="gpt-5.4-mini",
        )
        == 0
    )


def test_long_text():
    short_text = "Invoice total: 500 EUR."
    long_text = (short_text + " ") * 100

    assert count_tokens(
        long_text,
        "gpt-5.4-mini",
    ) > count_tokens(
        short_text,
        "gpt-5.4-mini",
    )


def test_encoding_cache():
    first = get_encoding("gpt-5.4-mini")
    second = get_encoding("gpt-5.4-mini")

    assert first is second


def test_unknown_model_fallback():
    get_encoding.cache_clear()

    fallback_encoding = Mock()

    try:
        with (
            patch(
                "app.services.token_counter.tiktoken.encoding_for_model",
                side_effect=KeyError("Unknown model"),
            ),
            patch(
                "app.services.token_counter.tiktoken.get_encoding",
                return_value=fallback_encoding,
            ) as fallback,
        ):
            result = get_encoding("unknown-model")

            assert result is fallback_encoding

            fallback.assert_called_once_with("o200k_base")

    finally:
        get_encoding.cache_clear()
