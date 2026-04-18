"""Tests for scorer.py."""
from __future__ import annotations

from llm_bench.models import Response, Task, TaskResult
from llm_bench.scorer import _percentile, score_task, summarise


def _t(id_: str, expect: tuple[str, ...] = ()) -> Task:
    return Task(id=id_, category="classify", prompt="x", expected_contains=expect)


def _r(task_id: str, output: str, latency_ms: int = 100, cost: float = 0.001) -> Response:
    return Response(
        task_id=task_id,
        model_id="m",
        output=output,
        latency_ms=latency_ms,
        tokens_in=10,
        tokens_out=5,
        cost_usd=cost,
    )


def test_score_task_any_of_match() -> None:
    task = _t("t1", ("negative",))
    r = _r("t1", "Negative sentiment")
    res = score_task(task, r)
    assert res.quality_score == 1.0
    assert "negative" in res.matched_terms


def test_score_task_no_match() -> None:
    task = _t("t1", ("positive",))
    r = _r("t1", "this is bad")
    res = score_task(task, r)
    assert res.quality_score == 0.0
    assert res.matched_terms == ()


def test_score_task_empty_expectations_is_always_correct() -> None:
    task = _t("t1", ())
    r = _r("t1", "anything")
    res = score_task(task, r)
    assert res.quality_score == 1.0


def test_percentile_edges() -> None:
    assert _percentile([], 0.5) == 0.0
    assert _percentile([42.0], 0.5) == 42.0
    assert _percentile([1.0, 2.0, 3.0, 4.0], 0.5) == 2.5


def test_summarise_aggregates_correctly() -> None:
    results = [
        TaskResult(
            task=_t("t1"),
            response=_r("t1", "ok", latency_ms=100, cost=0.001),
            quality_score=1.0,
        ),
        TaskResult(
            task=_t("t2"),
            response=_r("t2", "bad", latency_ms=300, cost=0.002),
            quality_score=0.0,
        ),
        TaskResult(
            task=_t("t3"),
            response=_r("t3", "ok", latency_ms=200, cost=0.003),
            quality_score=1.0,
        ),
    ]
    s = summarise("m", results)
    assert s.n_tasks == 3
    assert s.correct == 2
    assert s.quality == 2 / 3
    assert s.total_cost_usd == 0.006
    assert s.cost_per_correct_usd == 0.003
    assert s.latency_p50_ms == 200
    assert s.latency_mean_ms == 200


def test_summarise_handles_zero_correct() -> None:
    results = [
        TaskResult(
            task=_t("t1"),
            response=_r("t1", "bad"),
            quality_score=0.0,
        )
    ]
    s = summarise("m", results)
    assert s.cost_per_correct_usd is None
