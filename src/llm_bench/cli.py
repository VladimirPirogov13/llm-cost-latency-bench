"""CLI entrypoint."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from llm_bench.report import render
from llm_bench.runner import run_offline


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="llm-bench", description="LLM cost/latency/quality bench.")
    sub = p.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run the benchmark and write a markdown report.")
    run_p.add_argument("--task-set", type=Path, required=True, help="path to tasks.jsonl")
    run_p.add_argument(
        "--fixtures",
        type=Path,
        default=Path(__file__).resolve().parent.parent.parent / "fixtures",
        help="directory with responses-<model>.jsonl files (offline mode only)",
    )
    run_p.add_argument(
        "--models",
        nargs="+",
        default=["haiku-4-5", "gemini-3-1-flash-lite"],
        help="model ids from pricing.REGISTRY",
    )
    run_p.add_argument(
        "--mode",
        choices=["offline", "online"],
        default="offline",
    )
    run_p.add_argument("--out", type=Path, required=True, help="output markdown file")
    run_p.add_argument("--as-of", type=_parse_date, default=date.today())
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd == "run":
        if args.mode != "offline":
            print("❌ online mode is stubbed — use --mode offline with fixtures.", file=sys.stderr)
            return 2
        try:
            run = run_offline(
                tasks_path=args.task_set,
                fixtures_dir=args.fixtures,
                model_ids=args.models,
            )
        except (FileNotFoundError, KeyError) as exc:
            print(f"❌ {exc}", file=sys.stderr)
            return 1
        md = render(run, as_of=args.as_of)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
        print(f"✅ report written: {args.out}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
