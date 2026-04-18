"""60-second offline demo: runs the benchmark on the shipped fixtures."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from llm_bench.cli import main

REPO_ROOT = Path(__file__).resolve().parent.parent


def run() -> None:
    out = REPO_ROOT / "reports" / f"{date.today().isoformat()}.md"
    rc = main(
        [
            "run",
            "--task-set",
            str(REPO_ROOT / "fixtures" / "tasks.jsonl"),
            "--fixtures",
            str(REPO_ROOT / "fixtures"),
            "--models",
            "haiku-4-5",
            "gemini-3-1-flash-lite",
            "--mode",
            "offline",
            "--out",
            str(out),
            "--as-of",
            "2026-04-18",
        ]
    )
    if rc != 0:
        raise SystemExit(rc)


if __name__ == "__main__":
    run()
