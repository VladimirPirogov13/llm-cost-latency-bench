"""Tests for report.render — structure and headline pick."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from llm_bench.report import render
from llm_bench.runner import run_offline

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = REPO_ROOT / "fixtures"


def test_render_includes_required_sections() -> None:
    run = run_offline(
        tasks_path=FIXTURES / "tasks.jsonl",
        fixtures_dir=FIXTURES,
        model_ids=["haiku-4-5", "gemini-3-1-flash-lite"],
    )
    md = render(run, as_of=date(2026, 4, 18))
    assert "# LLM Cost / Latency / Quality Benchmark — 2026-04-18" in md
    assert "## Итоговая таблица" in md
    assert "## Покатегорийно" in md
    assert "🏆 Headline" in md
    # both models present
    assert "Claude Haiku 4.5" in md
    assert "Gemini 3.1 Flash-Lite" in md


def test_render_headline_is_lower_cost_per_correct() -> None:
    run = run_offline(
        tasks_path=FIXTURES / "tasks.jsonl",
        fixtures_dir=FIXTURES,
        model_ids=["haiku-4-5", "gemini-3-1-flash-lite"],
    )
    md = render(run, as_of=date(2026, 4, 18))
    # On the shipped fixture Flash-Lite must win (cheaper input, same quality).
    headline_line = next(line for line in md.splitlines() if "🏆 Headline" in line)
    assert "Gemini 3.1 Flash-Lite" in headline_line


def test_render_writes_per_task_grid() -> None:
    run = run_offline(
        tasks_path=FIXTURES / "tasks.jsonl",
        fixtures_dir=FIXTURES,
        model_ids=["haiku-4-5", "gemini-3-1-flash-lite"],
    )
    md = render(run, as_of=date(2026, 4, 18))
    # One row per task in the per-task grid section.
    for task_id in [
        "t01-classify-sentiment",
        "t02-classify-intent",
        "t03-extract-entities",
        "t04-extract-date",
        "t05-translate-en-ru",
        "t06-rewrite-tone",
        "t07-sql-select",
        "t08-summarise",
    ]:
        assert task_id in md
