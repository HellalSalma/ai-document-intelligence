from app.schemas.analysis_metrics import TokenUsage

MODEL_PRICING = {
    "gpt-5.4-mini": {
        "input": 0.75,
        "cached_input": 0.075,
        "output": 4.50,
    },
    "gpt-5.4-mini-2026-03-17": {
        "input": 0.75,
        "cached_input": 0.075,
        "output": 4.50,
    },
}

TOKENS_PER_MILLION = 1_000_000


def calculate_cost(
    model: str,
    usage: TokenUsage,
) -> float | None:
    pricing = MODEL_PRICING.get(model)

    if pricing is None:
        return None

    uncached_tokens = usage.input_tokens - usage.cached_tokens

    input_cost = (uncached_tokens * pricing["input"]) / TOKENS_PER_MILLION

    cached_input_cost = (
        usage.cached_tokens * pricing["cached_input"]
    ) / TOKENS_PER_MILLION

    output_cost = (usage.output_tokens * pricing["output"]) / TOKENS_PER_MILLION

    return input_cost + cached_input_cost + output_cost
