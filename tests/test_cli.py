"""End-to-end CLI test — invokes `llm_bench.cli.main` and reads the written file."""
from __future__ import annotations

from pathlib import Path

from llm_bench.cli import main

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = REPO_ROOT / "fixtures"


def test_cli_offline_writes_report(tmp_path: Path) -> None:
    out = tmp_path / "report.md"
    rc = main(
        [
            "run",
            "--task-set",
            str(FIXTURES / "tasks.jsonl"),
            "--fixtures",
            str(FIXTURES),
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
    assert rc == 0
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "Claude Haiku 4.5" in content
    assert "Gemini 3.1 Flash-Lite" in content


def test_cli_online_is_stubbed(tmp_path: Path) -> None:
    out = tmp_path / "report.md"
    rc = main(
        [
            "run",
            "--task-set",
            str(FIXTURES / "tasks.jsonl"),
            "--mode",
            "online",
            "--out",
            str(out),
        ]
    )
    assert rc == 2
