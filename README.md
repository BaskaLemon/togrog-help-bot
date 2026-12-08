# Tögrög Help Bot

[![CI](https://github.com/BaskaLemon/togrog-help-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/BaskaLemon/togrog-help-bot/actions/workflows/ci.yml)

A help-centre assistant for [Tögrög Wallet](https://github.com/BaskaLemon/togrog-wallet). It answers questions about limits, transfers, top-ups and account security from a set of Markdown articles, cites the section it used, and says "I don't know" instead of inventing an answer. English and Mongolian.

**Stack:** Python 3.13, FastAPI, Anthropic SDK, pytest, ruff, mypy (strict) · Next.js 16, TypeScript, Tailwind CSS 4, Playwright · GitHub Actions

## How it works

```
question ──▶ Next.js route handler ──▶ FastAPI /ask
                                         │
                                         ├─ tokenize (stopwords, stemming, synonym table)
                                         ├─ BM25 over 21 help-centre sections
                                         ├─ confident?  score ≥ MIN_SCORE and ≥ 40% of the question's terms covered
                                         │     no  ──▶ "not found" + support contact
                                         │     yes ──▶ API key set?  yes ──▶ Claude writes an answer from the top 3 sections only, with [n] citations
                                         │                           no  ──▶ quote the best section
                                         └─ sources + related questions
```

Decisions worth reading:

- **Retrieval is hand-written BM25, not a vector database.** The corpus is 21 sections. BM25 is explainable, has no extra service to run, and a synonym table handles how people really ask ("how much does a transfer cost" → the fees section).
- **Search quality is a test, not a feeling.** `tests/eval_questions.py` holds 29 real-style questions with the section that should answer each. CI fails if top-1 accuracy drops below 85% or top-3 below 95%. Current: **25/29 top-1 (86%), 28/29 top-3 (97%)**. Off-topic questions must be declined.
- **The model can't go beyond the docs.** The prompt only contains the retrieved sections, and the model is told to answer from them or say it doesn't know. If the model call fails, the bot falls back to quoting.
- **Works without an API key.** Quote mode is the default, so the project runs and tests offline. The browser never sees the bot's URL or key: the Next.js route handler proxies the request.

## Run it

```bash
# API (http://localhost:8000, docs at /docs)
cd api
uv sync
cp .env.example .env        # optional: add ANTHROPIC_API_KEY for written answers
uv run fastapi dev src/helpbot/main.py

# Web (http://localhost:3002)
cd web
bun install
BOT_URL=http://localhost:8000 bun run dev -p 3002
```

Or the API in Docker: `docker build -t togrog-help-bot api && docker run -p 8000:8000 togrog-help-bot`.

## Tests

```bash
cd api && uv run ruff check && uv run mypy && uv run pytest   # 52 tests: chunking, retrieval quality, API
cd web && bun run build && bun run test:e2e                   # 5 Playwright tests against the real Python bot
```

## Editing the help content

Articles live in `api/content/*.md`. Each `##` heading becomes one searchable section. After editing, run `pytest`: if a change makes search worse, the evaluation test says which question broke.

## API

| Method | Path | |
|---|---|---|
| `POST` | `/ask` | `{ "question": "..." }` → `{ answer, mode: "quoted" \| "generated" \| "not_found", sources, related }` |
| `GET` | `/topics` | All help sections |
| `GET` | `/health` | Section count and whether written answers are on |
