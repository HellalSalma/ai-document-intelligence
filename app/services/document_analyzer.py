import json
from time import perf_counter

from openai import AsyncOpenAI

from app.core.config import Settings
from app.core.exceptions import TokenLimitExceededError
from app.prompts.analysis import build_analysis_prompt
from app.prompts.classification import (
    DOCUMENT_CATEGORIES,
    build_classification_prompt,
)
from app.schemas.analysis_metrics import (
    AnalysisMetrics,
    DocumentAnalysisResult,
    TokenUsage,
)
from app.schemas.document_analysis import DocumentAnalysis
from app.services.cost_calculator import calculate_cost
from app.services.token_counter import count_tokens


class DocumentAnalyzer:
    def __init__(
        self,
        client: AsyncOpenAI,
        settings: Settings,
    ) -> None:
        self._client = client
        self._settings = settings

    def _validate_input(
        self,
        document_text: str,
        instructions: str,
        schema: str = "",
    ) -> int:
        if not document_text.strip():
            raise ValueError("Document text cannot be empty.")

        model = self._settings.openai_model

        estimated_tokens = (
            count_tokens(document_text, model)
            + count_tokens(instructions, model)
            + count_tokens(schema, model)
        )

        if estimated_tokens > self._settings.openai_max_input_tokens:
            raise TokenLimitExceededError(
                f"Estimated input contains {estimated_tokens} tokens. "
                f"Maximum allowed: "
                f"{self._settings.openai_max_input_tokens} tokens."
            )

        return estimated_tokens

    async def classify_document(self, document_text: str) -> str:
        instructions = build_classification_prompt()

        self._validate_input(
            document_text=document_text,
            instructions=instructions,
        )

        response = await self._client.responses.create(
            model=self._settings.openai_model,
            instructions=instructions,
            input=document_text,
            max_output_tokens=min(
                100,
                self._settings.openai_max_output_tokens,
            ),
            store=False,
        )

        if response.status != "completed":
            raise RuntimeError("Document classification did not complete.")

        category = response.output_text.strip().lower()

        if category not in DOCUMENT_CATEGORIES:
            raise ValueError("Invalid document category returned by the model.")

        return category

    async def analyze_document(
        self,
        document_text: str,
    ) -> DocumentAnalysisResult:
        instructions = build_analysis_prompt()

        schema = json.dumps(
            DocumentAnalysis.model_json_schema(),
            ensure_ascii=False,
            separators=(",", ":"),
        )

        estimated_input_tokens = self._validate_input(
            document_text=document_text,
            instructions=instructions,
            schema=schema,
        )

        start_time = perf_counter()

        response = await self._client.responses.parse(
            model=self._settings.openai_model,
            instructions=instructions,
            input=document_text,
            text_format=DocumentAnalysis,
            max_output_tokens=self._settings.openai_max_output_tokens,
            store=False,
        )

        latency_ms = (perf_counter() - start_time) * 1000

        if response.status != "completed":
            raise RuntimeError("Document analysis did not complete.")

        analysis = response.output_parsed

        if analysis is None:
            raise RuntimeError("No structured document analysis returned.")

        usage = None
        estimated_cost = None

        if response.usage is not None:
            usage = TokenUsage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                total_tokens=response.usage.total_tokens,
                cached_tokens=(response.usage.input_tokens_details.cached_tokens),
                reasoning_tokens=(
                    response.usage.output_tokens_details.reasoning_tokens
                ),
            )

            estimated_cost = calculate_cost(
                model=response.model,
                usage=usage,
            )

        metrics = AnalysisMetrics(
            model=response.model,
            estimated_input_tokens=estimated_input_tokens,
            usage=usage,
            estimated_cost_usd=estimated_cost,
            latency_ms=round(latency_ms, 2),
        )

        return DocumentAnalysisResult(
            analysis=analysis,
            metrics=metrics,
        )
