import json
import logging
from time import perf_counter

from openai import AsyncOpenAI
from pydantic import ValidationError

from app.clients.error_handler import handle_llm_errors
from app.clients.response_validator import validate_llm_response
from app.core.config import Settings
from app.core.exceptions import (
    LLMInvalidResponseError,
    TokenLimitExceededError,
)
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

logger = logging.getLogger(__name__)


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

        async with handle_llm_errors(
            timeout=self._settings.llm_request_timeout,
        ):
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

        validate_llm_response(response)

        category = response.output_text.strip().lower()

        if category not in DOCUMENT_CATEGORIES:
            logger.warning("Invalid document category returned.")

            raise LLMInvalidResponseError(
                "Invalid document category returned by the model."
            )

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
        async with handle_llm_errors(
            timeout=self._settings.llm_request_timeout,
        ):
            response = await self._client.responses.parse(
                model=self._settings.openai_model,
                instructions=instructions,
                input=document_text,
                text_format=DocumentAnalysis,
                max_output_tokens=self._settings.openai_max_output_tokens,
                store=False,
            )

        latency_ms = (perf_counter() - start_time) * 1000
        validate_llm_response(response)

        analysis = response.output_parsed

        if not isinstance(analysis, DocumentAnalysis):
            logger.warning("Structured document analysis is missing.")

            raise LLMInvalidResponseError(
                "No valid structured document analysis returned."
            )

        usage = None
        estimated_cost = None

        try:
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

        except ValidationError as exc:
            logger.warning("Invalid LLM usage or metrics.")

            raise LLMInvalidResponseError(
                "The LLM returned invalid analysis metrics."
            ) from exc

        logger.info(
            "Document analysis completed: "
            "model=%s input_tokens=%s output_tokens=%s "
            "estimated_cost_usd=%s latency_ms=%.2f",
            metrics.model,
            usage.input_tokens if usage else None,
            usage.output_tokens if usage else None,
            metrics.estimated_cost_usd,
            metrics.latency_ms,
        )

        return DocumentAnalysisResult(
            analysis=analysis,
            metrics=metrics,
        )
