"""Deterministic substring-based quality scoring + latency aggregation."""
from __future__ import annotations

import math
from collections.abc import Iterable

from llm_bench.models import ModelSummary, Response, Task, TaskResult


def score_task(task: Task, response: Response) -> TaskResult:
    """Score one (task, response) pair.

    Semantics: `expected_contains` is treated with **any-of** semantics — if at
    least one of the expected terms is found (case-insensitive substring) in
    the output, the task is considered correct. When `expected_contains` is
    empty, the task is auto-correct (creative/open generation — track latency
    and cost only).
    """
    if not task.expected_contains:
        return TaskResult(task=task, response=response, quality_score=1.0, matched_terms=())
    out_lc = response.output.lower()
    matched: list[str] = []
    for term in task.expected_contains:
        if term and term.lower() in out_lc:
            matched.append(term)
    quality = 1.0 if matched else 0.0
    return TaskResult(
        task=task,
        response=response,
        quality_score=quality,
        matched_terms=tuple(matched),
    )


def _percentile(values: list[float], q: float) -> float:
    """Linear-interp percentile; empty → 0.0."""
    if not values:
        return 0.0
    values_sorted = sorted(values)
    if len(values_sorted) == 1:
        return values_sorted[0]
    rank = q * (len(values_sorted) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return values_sorted[lo]
    frac = rank - lo
    return values_sorted[lo] + (values_sorted[hi] - values_sorted[lo]) * frac


def summarise(model_id: str, results: Iterable[TaskResult]) -> ModelSummary:
    """Aggregate per-model across task results."""
    results_list = [r for r in results if r.response.model_id == model_id]
    if not results_list:
        return ModelSummary(
            model_id=model_id,
            n_tasks=0,
            correct=0,
            quality=0.0,
            total_cost_usd=0.0,
            cost_per_correct_usd=None,
            latency_p50_ms=0.0,
            latency_p95_ms=0.0,
            latency_mean_ms=0.0,
        )
    correct = int(sum(r.quality_score for r in results_list))
    total_cost = sum(r.response.cost_usd for r in results_list)
    latencies = [float(r.response.latency_ms) for r in results_list]
    return ModelSummary(
        model_id=model_id,
        n_tasks=len(results_list),
        correct=correct,
        quality=correct / len(results_list),
        total_cost_usd=round(total_cost, 8),
        cost_per_correct_usd=(round(total_cost / correct, 8) if correct else None),
        latency_p50_ms=round(_percentile(latencies, 0.5), 2),
        latency_p95_ms=round(_percentile(latencies, 0.95), 2),
        latency_mean_ms=round(sum(latencies) / len(latencies), 2),
    )
