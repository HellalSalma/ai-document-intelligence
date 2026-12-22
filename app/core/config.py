from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: SecretStr
    openai_model: str = "gpt-5.4-mini"
    openai_max_input_tokens: int = Field(default=20_000, gt=0)
    openai_max_output_tokens: int = Field(default=1_500, gt=0)

    openai_timeout: float = Field(default=30.0, gt=0.0)
    openai_max_retries: int = Field(default=2, ge=0)

    llm_request_timeout: float = Field(default=60.0, gt=0)
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
