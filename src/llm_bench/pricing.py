"""Pricing registry and cost math.

!!! Last updated: 2026-04-18.
Prices change — verify against provider pricing pages before publishing numbers.
"""
from __future__ import annotations

from datetime import date

from llm_bench.models import ModelSpec, Response

# Date the registry below was last refreshed against public pricing pages.
PRICING_UPDATED_AT: date = date(2026, 4, 18)


REGISTRY: dict[str, ModelSpec] = {
    "haiku-4-5": ModelSpec(
        id="haiku-4-5",
        provider="anthropic",
        display_name="Claude Haiku 4.5",
        api_id="claude-haiku-4-5-20251001",
        input_price_per_m=1.00,   # USD / 1M input tokens (approx public pricing)
        output_price_per_m=5.00,  # USD / 1M output tokens
    ),
    "gemini-3-1-flash-lite": ModelSpec(
        id="gemini-3-1-flash-lite",
        provider="google",
        display_name="Gemini 3.1 Flash-Lite",
        api_id="gemini-3.1-flash-lite",
        input_price_per_m=0.25,   # confirmed in Google announcement 2026-04-17
        output_price_per_m=1.00,  # typical Flash-Lite output multiplier
    ),
    "gpt-4o-mini": ModelSpec(
        id="gpt-4o-mini",
        provider="openai",
        display_name="GPT-4o mini",
        api_id="gpt-4o-mini",
        input_price_per_m=0.15,
        output_price_per_m=0.60,
    ),
}


def calculate_cost(spec: ModelSpec, tokens_in: int, tokens_out: int) -> float:
    """Pure formula: cost = (in × input + out × output) / 1_000_000."""
    if tokens_in < 0 or tokens_out < 0:
        raise ValueError("token counts must be non-negative")
    return (tokens_in * spec.input_price_per_m + tokens_out * spec.output_price_per_m) / 1_000_000


def attach_cost(response: Response, spec: ModelSpec) -> Response:
    """Return a new Response with cost_usd filled in based on spec + usage."""
    if response.model_id != spec.id:
        raise ValueError(f"model mismatch: response={response.model_id} spec={spec.id}")
    cost = calculate_cost(spec, response.tokens_in, response.tokens_out)
    return Response(
        task_id=response.task_id,
        model_id=response.model_id,
        output=response.output,
        latency_ms=response.latency_ms,
        tokens_in=response.tokens_in,
        tokens_out=response.tokens_out,
        cost_usd=round(cost, 8),
    )
