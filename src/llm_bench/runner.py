"""Glue: tasks + providers + scorer → list[TaskResult] + list[ModelSummary]."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from llm_bench.models import ModelSpec, ModelSummary, Response, Task, TaskResult
from llm_bench.pricing import REGISTRY
from llm_bench.providers import load_responses_fixture, offline_run
from llm_bench.scorer import score_task, summarise


@dataclass
class BenchmarkRun:
    tasks: list[Task]
    results: list[TaskResult]
    summaries: list[ModelSummary]


def load_tasks(path: Path) -> list[Task]:
    """Read tasks.jsonl into a list of Task objects."""
    out: list[Task] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            out.append(
                Task(
                    id=raw["id"],
                    category=raw["category"],
                    prompt=raw["prompt"],
                    expected_contains=tuple(raw.get("expected_contains", [])),
                    max_output_tokens=int(raw.get("max_output_tokens", 200)),
                )
            )
    return out


def run_offline(
    tasks_path: Path,
    fixtures_dir: Path,
    model_ids: list[str],
) -> BenchmarkRun:
    """Run the benchmark for given model_ids using fixture replay."""
    tasks = load_tasks(tasks_path)
    all_results: list[TaskResult] = []
    summaries: list[ModelSummary] = []
    for model_id in model_ids:
        spec = _resolve_spec(model_id)
        fixture_path = fixtures_dir / f"responses-{model_id}.jsonl"
        responses_map = load_responses_fixture(fixture_path)
        responses: list[Response] = offline_run(tasks, spec, responses_map)
        per_model_results = [
            score_task(t, r) for t, r in zip(tasks, responses, strict=True)
        ]
        all_results.extend(per_model_results)
        summaries.append(summarise(model_id, per_model_results))
    return BenchmarkRun(tasks=tasks, results=all_results, summaries=summaries)


def _resolve_spec(model_id: str) -> ModelSpec:
    if model_id not in REGISTRY:
        raise KeyError(f"unknown model_id: {model_id}. Known: {sorted(REGISTRY)}")
    return REGISTRY[model_id]
