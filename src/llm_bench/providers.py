"""Providers: offline (fixture replay) + lazy online adapters.

Online providers import their SDKs only when actually invoked, so offline tests
never touch `anthropic` / `google-genai` packages. Adapters are simple stubs —
they map (Task, ModelSpec) → Response. Full production calls are expected to
be added later in project-003 expansion.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import TYPE_CHECKING

from llm_bench.models import ModelSpec, Response, Task
from llm_bench.pricing import attach_cost

if TYPE_CHECKING:  # pragma: no cover
    pass


class ProviderError(RuntimeError):
    pass


# --- offline / fixture replay --------------------------------------------------------

def load_responses_fixture(path: Path) -> dict[str, Response]:
    """Load a JSONL file of pre-recorded responses. Key = task_id."""
    out: dict[str, Response] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            out[raw["task_id"]] = Response(
                task_id=raw["task_id"],
                model_id=raw["model_id"],
                output=raw["output"],
                latency_ms=int(raw["latency_ms"]),
                tokens_in=int(raw["tokens_in"]),
                tokens_out=int(raw["tokens_out"]),
                cost_usd=0.0,  # will be attached below
            )
    return out


def offline_run(
    tasks: list[Task],
    spec: ModelSpec,
    responses: dict[str, Response],
) -> list[Response]:
    """Return fixture responses for `tasks`, filling cost via pricing."""
    out: list[Response] = []
    for task in tasks:
        if task.id not in responses:
            raise ProviderError(
                f"fixture for model={spec.id} missing response for task={task.id}"
            )
        out.append(attach_cost(responses[task.id], spec))
    return out


# --- online adapters (lazy imports) --------------------------------------------------

def online_run_anthropic(tasks: list[Task], spec: ModelSpec) -> list[Response]:  # pragma: no cover
    import anthropic

    client = anthropic.Anthropic()
    responses: list[Response] = []
    for task in tasks:
        start = time.perf_counter()
        msg = client.messages.create(
            model=spec.api_id,
            max_tokens=task.max_output_tokens,
            messages=[{"role": "user", "content": task.prompt}],
        )
        latency_ms = int((time.perf_counter() - start) * 1000)
        text = "".join(
            block.text for block in msg.content if getattr(block, "type", None) == "text"
        )
        r = Response(
            task_id=task.id,
            model_id=spec.id,
            output=text,
            latency_ms=latency_ms,
            tokens_in=msg.usage.input_tokens,
            tokens_out=msg.usage.output_tokens,
            cost_usd=0.0,
        )
        responses.append(attach_cost(r, spec))
    return responses


def online_run_google(tasks: list[Task], spec: ModelSpec) -> list[Response]:  # pragma: no cover
    from google import genai

    client = genai.Client()
    responses: list[Response] = []
    for task in tasks:
        start = time.perf_counter()
        resp = client.models.generate_content(model=spec.api_id, contents=task.prompt)
        latency_ms = int((time.perf_counter() - start) * 1000)
        usage = getattr(resp, "usage_metadata", None)
        tokens_in = getattr(usage, "prompt_token_count", 0) or 0
        tokens_out = getattr(usage, "candidates_token_count", 0) or 0
        r = Response(
            task_id=task.id,
            model_id=spec.id,
            output=resp.text or "",
            latency_ms=latency_ms,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=0.0,
        )
        responses.append(attach_cost(r, spec))
    return responses


def online_run(tasks: list[Task], spec: ModelSpec) -> list[Response]:  # pragma: no cover
    """Dispatch to the right provider SDK based on `spec.provider`."""
    if spec.provider == "anthropic":
        return online_run_anthropic(tasks, spec)
    if spec.provider == "google":
        return online_run_google(tasks, spec)
    raise ProviderError(f"online provider not implemented: {spec.provider}")
