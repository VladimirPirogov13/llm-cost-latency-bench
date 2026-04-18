# Methodology — LLM Cost/Latency Benchmark

## 1. Выбранный подход vs альтернативы

| Вариант | Плюсы | Минусы | Почему не выбрали |
|---|---|---|---|
| A. **LLM-judge** на каждый ответ | Работает на свободных генерациях | Дорого ($ ≈ ×3), недетерминированно, bias in favour of «свой» provider | overkill для day-scope; CI станет недетерминированным |
| B. **Ровное сравнение токенов** (BLEU/ROUGE) | Классика | Бесполезно на модальностях «классификация / извлечение» | нерелевантно под реальный batch-workload |
| C. **Substring-containment score + опциональный LLM-critic** | Детерминированно, $0 в CI, легко расширять | Шумит на творческих генерациях | **✅ выбрано** — критика включается только под нужные кейсы |
| D. «Голосование» нескольких LLM | Устойчиво к одиночным ошибкам судьи | Сложно, дорого, медленно | избыточно для day-проекта |

## 2. Встроенные допущения

- Задачи в `tasks.jsonl` отобраны так, чтобы **≥ 80 %** были проверяемы через substring-containment (классификация, извлечение, короткие ответы).
- Цены считаем строго по формуле: `cost = (tokens_in × input_price + tokens_out × output_price) / 1_000_000`.
- Latency мерим на стороне клиента (wall-clock), включая сетевой RTT — это и есть то, что пользователь реально ощущает.
- В offline-режиме latency не переподсчитывается — берётся из фикстуры.

## 3. Как измеряется качество

- **quality_score** per task: `1` если все строки из `expected_contains` (list[str]) найдены в ответе (case-insensitive substring), иначе `0`. Для многокатегорных задач `expected_contains` — список синонимов; матч ≥ 1 считается попаданием.
- **overall_quality**: `sum(quality_score) / len(tasks)` — доля правильных.
- **cost_per_correct**: `total_cost_usd / correct_count` — главная метрика, чем ниже — тем лучше.
- **latency_p50 / p95**: перцентили по всем задачам модели.

Порог прохождения: **quality ≥ 0.6** для модели (иначе её нельзя сравнивать по $/correct — мусор).

## 4. Валидация

- `fixtures/tasks.jsonl` — 8 задач из 5 категорий (classify / extract / translate / rewrite / sql).
- `fixtures/responses-haiku-4-5.jsonl` — синтетические pre-recorded ответы (для CI-воспроизводимости).
- `fixtures/responses-gemini-3-1-flash-lite.jsonl` — то же.
- Snapshot-тест: `tests/test_report.py::test_snapshot_renders` — если меняется формат отчёта, тест упадёт.

## 5. Где подход сломается

- **Pricing меняется чаще, чем обновляем словарь** → цифры устаревают. Смягчение: в README дата «as of», в CI тест, который предупреждает, если `PRICING.updated_at` старше 45 дней.
- **Tokenizer mismatch**: мы считаем токены провайдерскими эндпоинтами (usage block). Если провайдер не вернул usage — cost = 0 и строка помечается флагом `billable=False`.
- **Creative-writing задачи**: substring-score не работает → quality штрафуется. Частичное решение — LLM-critic опциональным флагом, но CI без него.
- **Latency vs load**: мерим single-user latency. На нагруженных временах цифры у обоих провайдеров могут разъезжаться в 2–3×. Замеры делаем в одном и том же 15-минутном окне.

## 6. Ссылки

- Новости 2026-04-17: [Gemini 3.1 Flash-Lite @ llm-stats.com](https://llm-stats.com/ai-news), [Claude Opus 4.7 + Code updates @ Releasebot](https://releasebot.io/updates/anthropic).
- Pricing-словари: Anthropic pricing page, Google AI Studio pricing.
- Утренний news-scan: `../project-001-news-scan-bot/daily-logs/2026-04-18-news-scan.md`.
