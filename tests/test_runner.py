"""End-to-end test of run_offline."""
from __future__ import annotations

from pathlib import Path

import pytest

from llm_bench.runner import load_tasks, run_offline

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = REPO_ROOT / "fixtures"


def test_load_tasks_reads_all_tasks() -> None:
    tasks = load_tasks(FIXTURES / "tasks.jsonl")
    assert len(tasks) == 8
    assert {t.category for t in tasks} == {"classify", "extract", "translate", "rewrite", "sql"}


def test_run_offline_produces_summaries_for_both_models() -> None:
    run = run_offline(
        tasks_path=FIXTURES / "tasks.jsonl",
        fixtures_dir=FIXTURES,
        model_ids=["haiku-4-5", "gemini-3-1-flash-lite"],
    )
    assert len(run.summaries) == 2
    for s in run.summaries:
        assert s.n_tasks == 8
        assert 0.0 <= s.quality <= 1.0


def test_run_offline_raises_on_unknown_model() -> None:
    with pytest.raises(KeyError):
        run_offline(
            tasks_path=FIXTURES / "tasks.jsonl",
            fixtures_dir=FIXTURES,
            model_ids=["nonexistent-model"],
        )
