"""Tests for providers.offline path."""
from __future__ import annotations

from pathlib import Path

import pytest

from llm_bench.models import Task
from llm_bench.pricing import REGISTRY
from llm_bench.providers import ProviderError, load_responses_fixture, offline_run

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = REPO_ROOT / "fixtures"


def test_load_fixture_parses_all_responses() -> None:
    resp = load_responses_fixture(FIXTURES / "responses-haiku-4-5.jsonl")
    assert len(resp) == 8
    assert resp["t01-classify-sentiment"].output.lower() == "negative"


def test_offline_run_raises_if_task_missing_in_fixture() -> None:
    fixture = load_responses_fixture(FIXTURES / "responses-haiku-4-5.jsonl")
    unknown = Task(id="bogus", category="classify", prompt="x", expected_contains=())
    with pytest.raises(ProviderError):
        offline_run([unknown], REGISTRY["haiku-4-5"], fixture)


def test_offline_run_fills_cost() -> None:
    fixture = load_responses_fixture(FIXTURES / "responses-gemini-3-1-flash-lite.jsonl")
    tasks = [Task(id="t01-classify-sentiment", category="classify", prompt="x", expected_contains=())]
    out = offline_run(tasks, REGISTRY["gemini-3-1-flash-lite"], fixture)
    assert out[0].cost_usd > 0
