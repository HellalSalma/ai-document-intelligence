import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings


def test_settings_defaults():
    settings = Settings(
        openai_api_key="test-key",
        _env_file=None,
    )

    assert settings.openai_model
    assert settings.openai_max_input_tokens > 0
    assert settings.openai_max_output_tokens > 0
    assert settings.openai_timeout > 0
    assert settings.llm_request_timeout > 0


def test_api_key_is_secret(settings):
    assert settings.openai_api_key.get_secret_value() == "test-key"
    assert "test-key" not in repr(settings)


@pytest.mark.parametrize(
    "field,value",
    [
        ("openai_max_input_tokens", 0),
        ("openai_max_output_tokens", -1),
        ("openai_timeout", 0),
        ("openai_max_retries", -1),
        ("llm_request_timeout", 0),
    ],
)
def test_invalid_settings(field, value):
    with pytest.raises(ValidationError):
        Settings(
            openai_api_key="test-key",
            _env_file=None,
            **{field: value},
        )


def test_settings_cache(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    get_settings.cache_clear()

    try:
        first = get_settings()
        second = get_settings()

        assert first is second

    finally:
        get_settings.cache_clear()
