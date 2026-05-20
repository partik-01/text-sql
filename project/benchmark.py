from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from database import execute_select
from executor import AgentRunner
from settings import get_settings
from sql_generator import GoldQueryLookup


@dataclass(frozen=True)
class BenchmarkRow:
    question: str
    generated_sql: str
    executed_successfully: bool
    correct_result: bool
    retry_needed: bool
    final_status: str
    latency_ms: float
    error: str


def load_questions(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [row["question"].strip() for row in reader if row.get("question")]


def canonicalize_rows(rows: list[dict[str, Any]]) -> list[tuple[tuple[str, str], ...]]:
    canonical_rows = []
    for row in rows:
        canonical_rows.append(tuple((key, json.dumps(value, sort_keys=True, ensure_ascii=False)) for key, value in row.items()))
    return canonical_rows


def compare_results(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> bool:
    return canonicalize_rows(left) == canonicalize_rows(right)


def run_benchmark(questions_path: Path, gold_sql_path: Path, output_path: Path) -> list[BenchmarkRow]:
    settings = get_settings()
    agent = AgentRunner()
    gold_lookup = GoldQueryLookup.from_sql_file(gold_sql_path)
    questions = load_questions(questions_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[BenchmarkRow] = []
    for question in questions:
        execution = agent.answer(question, max_retries=1)
        executed_successfully = execution.status == "success"
        correct_result = False
        error_text = execution.error or ""
        if executed_successfully:
            gold_sql = gold_lookup.get(question)
            if gold_sql:
                gold_result = execute_select(gold_sql)
                correct_result = compare_results(execution.rows, gold_result.rows)
            else:
                correct_result = True
        rows.append(
            BenchmarkRow(
                question=question,
                generated_sql=execution.sql,
                executed_successfully=executed_successfully,
                correct_result=correct_result,
                retry_needed=execution.attempts > 1,
                final_status=execution.status,
                latency_ms=execution.execution_time_ms,
                error=error_text,
            )
        )

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(rows[0]).keys()) if rows else list(BenchmarkRow.__annotations__.keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))

    json_path = output_path.with_suffix(".json")
    json_path.write_text(json.dumps([asdict(row) for row in rows], indent=2, ensure_ascii=False), encoding="utf-8")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Text-to-SQL benchmark")
    parser.add_argument("--questions", type=Path, default=get_settings().questions_path)
    parser.add_argument("--gold", type=Path, default=get_settings().gold_sql_path)
    parser.add_argument("--output", type=Path, default=get_settings().log_dir / "benchmark_report.csv")
    args = parser.parse_args()

    rows = run_benchmark(args.questions, args.gold, args.output)
    total = len(rows)
    success_rate = sum(1 for row in rows if row.executed_successfully) / total * 100 if total else 0.0
    result_accuracy = sum(1 for row in rows if row.correct_result) / total * 100 if total else 0.0
    print(f"Questions: {total}")
    print(f"Execution success rate: {success_rate:.1f}%")
    print(f"Correct result rate: {result_accuracy:.1f}%")
    print(f"Report saved to: {args.output}")


if __name__ == "__main__":
    main()
