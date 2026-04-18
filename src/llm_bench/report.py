"""Render BenchmarkRun into a deterministic markdown report."""
from __future__ import annotations

from datetime import date

from llm_bench.models import ModelSummary, TaskResult
from llm_bench.pricing import PRICING_UPDATED_AT, REGISTRY
from llm_bench.runner import BenchmarkRun


def render(run: BenchmarkRun, as_of: date) -> str:
    lines: list[str] = []
    lines.append(f"# LLM Cost / Latency / Quality Benchmark — {as_of.isoformat()}")
    lines.append("")
    lines.append(
        f"> Pricing as of **{PRICING_UPDATED_AT.isoformat()}**. "
        f"{len(run.tasks)} задач, {len(run.summaries)} модели. Offline-режим (replay)."
    )
    lines.append("")

    lines.append("## Итоговая таблица")
    lines.append("")
    lines.append(
        "| Model | Quality | Latency p50 | Latency p95 | Total $ | $ / correct |"
    )
    lines.append("|---|---|---|---|---|---|")
    for s in run.summaries:
        display = REGISTRY[s.model_id].display_name if s.model_id in REGISTRY else s.model_id
        cost_per = f"${s.cost_per_correct_usd:.6f}" if s.cost_per_correct_usd is not None else "—"
        lines.append(
            f"| **{display}** | {s.quality:.2%} ({s.correct}/{s.n_tasks}) "
            f"| {s.latency_p50_ms:.0f} ms | {s.latency_p95_ms:.0f} ms "
            f"| ${s.total_cost_usd:.6f} | {cost_per} |"
        )
    lines.append("")

    winner = _pick_winner(run.summaries)
    if winner:
        display = REGISTRY[winner.model_id].display_name if winner.model_id in REGISTRY else winner.model_id
        lines.append(f"**🏆 Headline:** **{display}** даёт самую низкую стоимость за правильный ответ.")
        lines.append("")

    lines.append("## Покатегорийно")
    lines.append("")
    lines.append("| Task | Category | " + " | ".join(
        f"{REGISTRY[s.model_id].display_name if s.model_id in REGISTRY else s.model_id}"
        for s in run.summaries
    ) + " |")
    lines.append("|---|---|" + "|".join(["---"] * len(run.summaries)) + "|")
    by_task: dict[str, dict[str, TaskResult]] = {}
    for r in run.results:
        by_task.setdefault(r.task.id, {})[r.response.model_id] = r
    for task in run.tasks:
        row = [f"`{task.id}`", task.category]
        for s in run.summaries:
            tr = by_task.get(task.id, {}).get(s.model_id)
            cell = "✅" if tr and tr.quality_score >= 1.0 else "❌"
            row.append(cell)
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")

    lines.append("## Задачи")
    lines.append("")
    for task in run.tasks:
        lines.append(f"### `{task.id}` ({task.category})")
        lines.append("")
        lines.append(f"> {task.prompt}")
        lines.append("")
        if task.expected_contains:
            lines.append(f"_expected-contains (any-of):_ `{', '.join(task.expected_contains)}`")
            lines.append("")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("_Файл сгенерирован `llm-bench`. Методология — в `METHODOLOGY.md`._")
    return "\n".join(lines)


def _pick_winner(summaries: list[ModelSummary]) -> ModelSummary | None:
    """Winner = lowest cost per correct answer AND quality ≥ 0.6."""
    candidates = [s for s in summaries if s.quality >= 0.6 and s.cost_per_correct_usd is not None]
    if not candidates:
        return None
    return min(candidates, key=lambda s: s.cost_per_correct_usd)  # type: ignore[arg-type,return-value]
