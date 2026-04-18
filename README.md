# 002 — LLM Cost/Latency Benchmark: Gemini 3.1 Flash-Lite vs Claude Haiku 4.5

> Первый публичный день челленджа **100 AI-проектов за 100 дней** (2026-04-18). Честный кросс-провайдерский бенчмарк двух самых дешёвых флагманов после релизов 2026-04-17: **Gemini 3.1 Flash-Lite ($0.25/M input)** и **Claude Haiku 4.5**. Замеряем latency p50/p95, стоимость, качество ответа — и считаем главную метрику дня: **$/правильный-ответ**.

![day](https://img.shields.io/badge/day-002%2F100-blue)
![scope](https://img.shields.io/badge/scope-day-brightgreen)
![CI](https://github.com/VladimirPirogov13/llm-cost-latency-bench/actions/workflows/ci.yml/badge.svg)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

---

## 1. Problem

Google выкатил Gemini 3.1 Flash-Lite 17 апреля 2026 с ценником $0.25 / M input и «2.5× faster». Anthropic в тот же день показал Opus 4.7 / улучшения Claude Code, но **дешёвый Haiku 4.5** тоже в строю. Когда ты ночью выбираешь модель под batch-workload (триаж тикетов, классификация событий, переписывание текстов) — нужна **одна таблица** с честными цифрами, а не чьи-то скриншоты в Твиттере.

## 2. Solution

`llm-bench run --task-set fixtures/tasks.jsonl --out reports/YYYY-MM-DD.md` прогоняет одну и ту же батарею промптов через обе модели (опц. +`gpt-4o-mini` для калибровки), считает:

- **cost_usd** — tokens × pricing registry;
- **latency_ms** — p50 / p95 / mean;
- **quality** — substring-match по `expected_contains` + опц. LLM-критик;
- **cost-per-correct** — итоговая метрика.

В offline-режиме работает по pre-recorded JSONL — нужен для воспроизводимого CI без ключей.

## 3. Architecture

```mermaid
flowchart LR
    Tasks[tasks.jsonl] --> Runner
    Runner --> Providers
    subgraph Providers
      Offline[Offline<br/>fixture replay]
      Anthropic[Anthropic<br/>Haiku 4.5]
      Gemini[Google<br/>Flash-Lite 3.1]
    end
    Providers --> Scorer[Scorer<br/>substring + latency]
    Pricing[pricing.py] --> Scorer
    Scorer --> Report[Markdown report]
    Report --> Out[reports/YYYY-MM-DD.md]
```

Полная диаграмма — [`docs/architecture.mmd`](docs/architecture.mmd).

## 4. Methodology

TL;DR: **substring-score вместо LLM-judge** — детерминированно, дёшево, воспроизводимо. LLM-критик включается опционально и **только** для `rel=2|3` кейсов, где substring-матч не сработал. Pricing держим в коде (`src/llm_bench/pricing.py`), **дата обновления** — в первой строке словаря. Подробно — [`METHODOLOGY.md`](METHODOLOGY.md).

## 5. Usage

```bash
git clone git@github.com:VladimirPirogov13/llm-cost-latency-bench.git
cd llm-cost-latency-bench
cp .env.example .env
make install
make demo                    # offline-прогон → reports/2026-04-18.md за <1 с
```

Online (нужен `ANTHROPIC_API_KEY` и/или `GOOGLE_API_KEY`):

```bash
llm-bench run --task-set fixtures/tasks.jsonl \
              --models haiku-4-5 gemini-3-1-flash-lite \
              --mode online \
              --out reports/$(date -u +%F).md
```

## 6. Verification cycles

- **A (всегда, CI):** ruff, pytest ≥ 70 % coverage, markdown-lint.
- **B (LLM-путь, опционально):** JSON-schema на Response, self-critique по rubric, snapshot-test офлайн-отчёта.
- Pricing integrity: `test_pricing_math.py` проверяет, что `cost_usd` совпадает с формулой `(tokens_in × input + tokens_out × output) / 1_000_000`.

## 7. Limitations

- Substring-метрика шумит на свободно-формных генерациях (creative writing) — для них включай опциональный LLM-critic.
- Цены зафиксированы на 2026-04-17. Потом устареют — нужно перепроверять ежемесячно.
- Online-прогон не ходит в CI (нет ключей) — только snapshot и pricing-math.
- Всего 8 задач в стартовом наборе. Надёжная статистика — от 30+; план на project-003 — расширение до 50.

## 8. License

MIT — см. [LICENSE](LICENSE).
