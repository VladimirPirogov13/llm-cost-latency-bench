"""Tests for pricing math and the registry."""
from __future__ import annotations

import pytest

from llm_bench.models import Response
from llm_bench.pricing import (
    PRICING_UPDATED_AT,
    REGISTRY,
    attach_cost,
    calculate_cost,
)


def test_registry_contains_flash_lite_at_announced_price() -> None:
    spec = REGISTRY["gemini-3-1-flash-lite"]
    assert spec.input_price_per_m == pytest.approx(0.25)


def test_calculate_cost_is_linear() -> None:
    spec = REGISTRY["haiku-4-5"]
    # 100k in × $1/M + 50k out × $5/M = $0.10 + $0.25 = $0.35
    assert calculate_cost(spec, 100_000, 50_000) == pytest.approx(0.35)


def test_calculate_cost_rejects_negatives() -> None:
    spec = REGISTRY["haiku-4-5"]
    with pytest.raises(ValueError):
        calculate_cost(spec, -1, 0)


def test_attach_cost_fills_response_cost() -> None:
    spec = REGISTRY["gemini-3-1-flash-lite"]
    r = Response(
        task_id="t",
        model_id="gemini-3-1-flash-lite",
        output="",
        latency_ms=100,
        tokens_in=1_000_000,
        tokens_out=1_000_000,
    )
    filled = attach_cost(r, spec)
    # 1M × 0.25 + 1M × 1.00 = 1.25
    assert filled.cost_usd == pytest.approx(1.25)


def test_attach_cost_rejects_mismatched_model() -> None:
    spec = REGISTRY["haiku-4-5"]
    r = Response(task_id="t", model_id="gemini-3-1-flash-lite", output="", latency_ms=1, tokens_in=0, tokens_out=0)
    with pytest.raises(ValueError):
        attach_cost(r, spec)


def test_pricing_updated_at_is_iso_date() -> None:
    # Guard against accidental drift of the "as-of" date.
    assert PRICING_UPDATED_AT.year == 2026
