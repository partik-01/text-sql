# Mini Text-to-SQL Agent

This project builds an agentic Text-to-SQL pipeline with Gemini and PostgreSQL.

## What it does

- Accepts a natural-language question
- Breaks it into a structured decomposition
- Generates SQL with Gemini
- Validates the SQL as read-only
- Executes the query against PostgreSQL
- Retries on errors
- Returns a human-readable summary

## Environment variables

Copy `project/.env.example` to `project/.env`, then fill in your own Gemini API key:

```bash
cp .env.example .env
```

Required values:

```env
POSTGRES_USER=appuser
POSTGRES_PASSWORD=apppass
POSTGRES_DB=appdb
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=appdb
DATABASE_USER=appuser
DATABASE_PASSWORD=apppass

GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.0-flash
LLM_PROVIDER=gemini
```

If `GEMINI_API_KEY` is missing or quota is unavailable, the app uses the local gold SQL file as a development fallback.

## Install

From the `project/` directory:

```bash
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn main:app --reload
```

POST to:

```http
POST /agent/sql
```

Example body:

```json
{
  "question": "How many customers are from the USA?"
}
```

## Run the benchmark

```bash
python benchmark.py --questions ../sql_questions_only.csv --gold sql_answers.sql --output logs/benchmark_report.csv
```

The benchmark writes both CSV and JSON reports into `project/logs/`.

## Logging

Every SQL execution attempt is logged to:

- `project/logs/sql_agent.log`
- `project/logs/query_executions.jsonl`

## Safety

Only `SELECT` queries are allowed. The validator blocks modifying statements and rejects unsafe SQL.
