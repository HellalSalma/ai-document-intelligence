from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.document_analysis import DocumentAnalysis


class TokenUsage(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    cached_tokens: int = Field(ge=0)
    reasoning_tokens: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_token_usage(self) -> Self:
        if self.cached_tokens > self.input_tokens:
            raise ValueError("Cached tokens cannot exceed input tokens.")

        if self.reasoning_tokens > self.output_tokens:
            raise ValueError("Reasoning tokens cannot exceed output tokens.")

        if self.total_tokens != self.input_tokens + self.output_tokens:
            raise ValueError("Total tokens must equal input plus output tokens.")

        return self


class AnalysisMetrics(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    model: str
    estimated_input_tokens: int = Field(ge=0)
    usage: TokenUsage | None
    estimated_cost_usd: float | None = Field(ge=0)
    latency_ms: float = Field(ge=0)


class DocumentAnalysisResult(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    analysis: DocumentAnalysis
    metrics: AnalysisMetrics
