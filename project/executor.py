from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from database import QueryResult, get_schema_snapshot, execute_select
from settings import get_settings
from sql_generator import Decomposition, GeminiSQLGenerator
from validator import SQLValidationError, validate_select_only


@dataclass(frozen=True)
class AgentExecution:
    question: str
    decomposition: dict[str, Any]
    sql: str
    result: Any
    rows: list[dict[str, Any]]
    columns: list[str]
    summary: str
    status: str
    attempts: int
    error: str | None = None
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        return payload

    def to_api_dict(self) -> dict[str, Any]:
        return {
            "sql": self.sql,
            "result": self._compact_result(self.result),
            "summary": self.summary,
            "status": self.status,
        }

    @staticmethod
    def _compact_result(result: Any) -> Any:
        if not isinstance(result, list):
            return result
        if len(result) <= 5:
            return result
        return {
            "row_count": len(result),
            "sample_rows": result[:5],
        }


class AgentRunner:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.generator = GeminiSQLGenerator()
        self.logger = self._build_logger()
        self.execution_log_path = self.settings.log_dir / "query_executions.jsonl"
        self.evaluation_log_path = self.settings.log_dir / "evaluation_report.csv"

    def answer(self, question: str, max_retries: int = 3) -> AgentExecution:
        schema = get_schema_snapshot()
        start_time = time.perf_counter()
        decomposition = self.generator.decompose(question, schema)
        self._log_json(
            {
                "stage": "decomposition",
                "question": question,
                "decomposition": decomposition.to_dict(),
                "provider": "gemini" if self.generator.uses_gemini else "fallback",
            }
        )

        sql = self.generator.generate_sql(question, decomposition, schema)
        last_error: str | None = None
        last_result: QueryResult | None = None

        for attempt in range(max_retries + 1):
            attempt_start = time.perf_counter()
            try:
                validate_select_only(sql)
                last_result = execute_select(sql)
                execution_ms = (time.perf_counter() - attempt_start) * 1000
                summary = self._summarize(question, last_result)
                self._log_json(
                    {
                        "stage": "execution",
                        "question": question,
                        "attempt": attempt + 1,
                        "sql": sql,
                        "status": "success",
                        "rows": last_result.row_count,
                        "execution_ms": round(execution_ms, 2),
                    }
                )
                return AgentExecution(
                    question=question,
                    decomposition=decomposition.to_dict(),
                    sql=sql,
                    result=self._format_result(last_result),
                    rows=last_result.rows,
                    columns=last_result.columns,
                    summary=summary,
                    status="success",
                    attempts=attempt + 1,
                    execution_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
                )
            except (SQLValidationError, Exception) as exc:  # noqa: BLE001
                last_error = str(exc)
                execution_ms = (time.perf_counter() - attempt_start) * 1000
                self._log_json(
                    {
                        "stage": "execution",
                        "question": question,
                        "attempt": attempt + 1,
                        "sql": sql,
                        "status": "error",
                        "error": last_error,
                        "execution_ms": round(execution_ms, 2),
                    }
                )
                self.logger.warning("SQL attempt %s failed for %s: %s", attempt + 1, question, last_error)
                if attempt >= max_retries:
                    break
                sql = self.generator.repair_sql(question, decomposition, schema, sql, last_error)

        return AgentExecution(
            question=question,
            decomposition=decomposition.to_dict(),
            sql=sql,
            result=[] if last_result is None else self._format_result(last_result),
            rows=[] if last_result is None else last_result.rows,
            columns=[] if last_result is None else last_result.columns,
            summary=f"Query failed after {max_retries + 1} attempts: {last_error}",
            status="failed",
            attempts=max_retries + 1,
            error=last_error,
            execution_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
        )

    def _build_logger(self) -> logging.Logger:
        logger = logging.getLogger("sql_agent")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.FileHandler(self.settings.log_dir / "sql_agent.log", encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
            logger.addHandler(handler)
        return logger

    def _log_json(self, payload: dict[str, Any]) -> None:
        with self.execution_log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")

    @staticmethod
    def _format_result(result: QueryResult) -> Any:
        if result.row_count == 1 and len(result.columns) == 1:
            return result.rows[0][result.columns[0]]
        return result.rows

    @staticmethod
    def _summarize(question: str, result: QueryResult) -> str:
        if result.row_count == 0:
            return "No rows were returned."
        if result.row_count == 1 and len(result.columns) == 1:
            value = result.rows[0][result.columns[0]]
            lowered = question.lower()
            if any(keyword in lowered for keyword in ["how many", "count", "number of"]):
                if "ship" in lowered and "order" in lowered and "usa" in lowered:
                    return f"There are {value} shipped orders from customers in USA."
                if "customer" in lowered and "usa" in lowered:
                    return f"There are {value} customers from USA."
                if "order" in lowered and "usa" in lowered:
                    return f"There are {value} orders from USA customers."
                return f"There are {value}."
            return f"The query returned {value}."
        first_row = result.rows[0]
        return f"Query returned {result.row_count} rows. First row: {first_row}."
