"""Plain dataclasses — kept frozen where possible for snapshot-stability."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelSpec:
    """Static description of a benchmarked model."""

    id: str  # internal slug e.g. "haiku-4-5"
    provider: str  # "anthropic" | "google" | "openai"
    display_name: str
    api_id: str  # ID used by the SDK call (e.g. "claude-haiku-4-5-20251001")
    input_price_per_m: float  # USD per 1M input tokens
    output_price_per_m: float  # USD per 1M output tokens


@dataclass(frozen=True)
class Task:
    """Single benchmark prompt with checkable expectations."""

    id: str
    category: str  # "classify" | "extract" | "translate" | "rewrite" | "sql"
    prompt: str
    expected_contains: tuple[str, ...] = ()  # any-of OR semantics — see scorer
    max_output_tokens: int = 200


@dataclass(frozen=True)
class Response:
    """Concrete response returned by a provider for one task."""

    task_id: str
    model_id: str
    output: str
    latency_ms: int
    tokens_in: int
    tokens_out: int
    cost_usd: float = 0.0  # filled by pricing.attach_cost


@dataclass
class TaskResult:
    """Joined view: task + response + scorer verdict."""

    task: Task
    response: Response
    quality_score: float  # 0.0 or 1.0 from substring scorer; floats reserved for future
    matched_terms: tuple[str, ...] = field(default_factory=tuple)


@dataclass
class ModelSummary:
    """Aggregate across all tasks for one model."""

    model_id: str
    n_tasks: int
    correct: int
    quality: float
    total_cost_usd: float
    cost_per_correct_usd: float | None  # None if zero correct
    latency_p50_ms: float
    latency_p95_ms: float
    latency_mean_ms: float
