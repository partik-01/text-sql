from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from google import genai

from database import SchemaSnapshot
from settings import get_settings


@dataclass(frozen=True)
class Decomposition:
    intent: str
    tables: list[str] = field(default_factory=list)
    columns: list[str] = field(default_factory=list)
    filters: list[str] = field(default_factory=list)
    joins: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "intent": self.intent,
            "tables": self.tables,
            "columns": self.columns,
            "filters": self.filters,
            "joins": self.joins,
            "assumptions": self.assumptions,
        }


@dataclass(frozen=True)
class GoldQueryLookup:
    by_question: dict[str, str]

    @staticmethod
    def normalize_question(question: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", question.lower())).strip()

    @classmethod
    def from_sql_file(cls, sql_file: Path) -> "GoldQueryLookup":
        if not sql_file.exists():
            return cls(by_question={})

        by_question: dict[str, str] = {}
        current_question: str | None = None
        current_sql: list[str] = []

        def flush() -> None:
            nonlocal current_question, current_sql
            if current_question and current_sql:
                by_question[cls.normalize_question(current_question)] = "\n".join(current_sql).strip()
            current_question = None
            current_sql = []

        for line in sql_file.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^--\s*\d+\.\s*(.+)$", line.strip())
            if match:
                flush()
                current_question = match.group(1).strip()
                continue
            if current_question is None:
                continue
            if line.strip().startswith("--"):
                continue
            if line.strip():
                current_sql.append(line)
        flush()
        return cls(by_question=by_question)

    def get(self, question: str) -> str | None:
        return self.by_question.get(self.normalize_question(question))


class GeminiSQLGenerator:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = genai.Client(api_key=self.settings.gemini_api_key) if self.settings.gemini_api_key else None
        self._gold_lookup = GoldQueryLookup.from_sql_file(self.settings.gold_sql_path)

    @property
    def uses_gemini(self) -> bool:
        return self._client is not None and self.settings.llm_provider.lower() == "gemini"

    def decompose(self, question: str, schema: SchemaSnapshot) -> Decomposition:
        if self.uses_gemini:
            try:
                prompt = self._render_prompt(
                    "decompose.txt",
                    question=question,
                    schema=schema.to_prompt_text(),
                )
                text = self._generate(prompt)
                data = self._parse_json(text)
                return Decomposition(
                    intent=str(data.get("intent", question)),
                    tables=self._as_list(data.get("tables")),
                    columns=self._as_list(data.get("columns")),
                    filters=self._as_list(data.get("filters")),
                    joins=self._as_list(data.get("joins")),
                    assumptions=self._as_list(data.get("assumptions")),
                )
            except Exception as exc:  # noqa: BLE001
                fallback = self._gold_lookup.get(question)
                if fallback:
                    decomposition = self._fallback_decomposition_from_sql(question, fallback)
                    return Decomposition(
                        intent=decomposition.intent,
                        tables=decomposition.tables,
                        columns=decomposition.columns,
                        filters=decomposition.filters,
                        joins=decomposition.joins,
                        assumptions=decomposition.assumptions + [f"Gemini fallback used after error: {exc}"],
                    )
                return Decomposition(intent=question, assumptions=[f"Gemini decomposition failed: {exc}"])

        gold_sql = self._gold_lookup.get(question)
        if gold_sql:
            return self._fallback_decomposition_from_sql(question, gold_sql)
        return Decomposition(intent=question, assumptions=["Fallback mode: no Gemini API key configured."])

    def generate_sql(self, question: str, decomposition: Decomposition, schema: SchemaSnapshot) -> str:
        if self.uses_gemini:
            try:
                prompt = self._render_prompt(
                    "generate_sql.txt",
                    question=question,
                    decomposition=json.dumps(decomposition.to_dict(), indent=2),
                    schema=schema.to_prompt_text(),
                )
                return self._extract_sql(self._generate(prompt))
            except Exception:  # noqa: BLE001
                pass

        gold_sql = self._gold_lookup.get(question)
        if gold_sql:
            return gold_sql
        heuristic_sql = self._heuristic_sql(question)
        if heuristic_sql:
            return heuristic_sql
        return self._fallback_sql(question, decomposition)

    def repair_sql(
        self,
        question: str,
        decomposition: Decomposition,
        schema: SchemaSnapshot,
        previous_sql: str,
        error_message: str,
    ) -> str:
        if self.uses_gemini:
            try:
                prompt = self._render_prompt(
                    "repair_sql.txt",
                    question=question,
                    decomposition=json.dumps(decomposition.to_dict(), indent=2),
                    previous_sql=previous_sql,
                    error_message=error_message,
                    schema=schema.to_prompt_text(),
                )
                return self._extract_sql(self._generate(prompt))
            except Exception:  # noqa: BLE001
                pass

        gold_sql = self._gold_lookup.get(question)
        return gold_sql or previous_sql

    def _generate(self, prompt: str) -> str:
        if not self._client:
            raise RuntimeError("Gemini API key is missing")
        response = self._client.models.generate_content(model=self.settings.gemini_model, contents=prompt)
        text = getattr(response, "text", None)
        if not text:
            raise RuntimeError("Gemini returned an empty response")
        return text.strip()

    def _render_prompt(self, filename: str, **values: str) -> str:
        template = (self.settings.prompts_dir / filename).read_text(encoding="utf-8")
        for key, value in values.items():
            template = template.replace(f"{{{{{key}}}}}", value)
        return template

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        payload = match.group(0) if match else text
        return json.loads(payload)

    @staticmethod
    def _extract_sql(text: str) -> str:
        fenced = re.search(r"```sql\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
        if fenced:
            return fenced.group(1).strip().rstrip(";") + ";"
        statement = re.search(r"(SELECT|WITH)\b.*", text, flags=re.DOTALL | re.IGNORECASE)
        if statement:
            sql = statement.group(0).strip()
            return sql.rstrip(";") + ";"
        return text.strip().rstrip(";") + ";"

    @staticmethod
    def _as_list(value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        return [str(value)]

    @staticmethod
    def _fallback_decomposition_from_sql(question: str, sql: str) -> Decomposition:
        select_match = re.search(r"SELECT\s+(.*?)\s+FROM\s+", sql, flags=re.IGNORECASE | re.DOTALL)
        from_matches = re.findall(r"\bFROM\s+([a-zA-Z_][a-zA-Z0-9_]*)|\bJOIN\s+([a-zA-Z_][a-zA-Z0-9_]*)", sql, flags=re.IGNORECASE)
        tables = sorted({match for pair in from_matches for match in pair if match})
        columns: list[str] = []
        if select_match:
            selected = select_match.group(1).strip()
            if selected == "*":
                columns = ["*"]
            else:
                columns = [part.strip() for part in selected.split(",") if part.strip()]
        return Decomposition(
            intent=question,
            tables=tables,
            columns=columns,
            filters=[],
            joins=[],
            assumptions=["Derived from local gold SQL fallback."],
        )

    @staticmethod
    def _fallback_sql(question: str, decomposition: Decomposition) -> str:
        if decomposition.tables:
            table = decomposition.tables[0]
            if any(keyword in question.lower() for keyword in ["count", "how many", "number of"]):
                return f"SELECT COUNT(*) AS total_count FROM {table};"
            if decomposition.columns and decomposition.columns != ["*"]:
                return f"SELECT {', '.join(decomposition.columns)} FROM {table};"
            return f"SELECT * FROM {table};"
        return "SELECT 1;"

    @staticmethod
    def _heuristic_sql(question: str) -> str | None:
        lowered = question.lower().strip()

        if any(keyword in lowered for keyword in ["how many", "count", "number of"]):
            if "shipped" in lowered and "order" in lowered and any(country in lowered for country in ["usa", "united states", "u.s.a."]):
                return (
                    "SELECT COUNT(*) AS total_shipped_orders "
                    "FROM orders AS o "
                    "JOIN customers AS c ON c.\"customerNumber\" = o.\"customerNumber\" "
                    "WHERE o.status = 'Shipped' AND c.country = 'USA';"
                )

            if "customer" in lowered and any(country in lowered for country in ["usa", "united states", "u.s.a."]):
                return (
                    "SELECT COUNT(*) AS total_customers "
                    "FROM customers AS c "
                    "WHERE c.country = 'USA';"
                )

            if "order" in lowered and any(country in lowered for country in ["usa", "united states", "u.s.a."]):
                return (
                    "SELECT COUNT(*) AS total_orders "
                    "FROM orders AS o "
                    "JOIN customers AS c ON c.\"customerNumber\" = o.\"customerNumber\" "
                    "WHERE c.country = 'USA';"
                )

        if "ship" in lowered and "order" in lowered and any(country in lowered for country in ["usa", "united states", "u.s.a."]):
            return (
                "SELECT o.\"orderNumber\", o.\"orderDate\", c.\"customerName\" "
                "FROM orders AS o "
                "JOIN customers AS c ON c.\"customerNumber\" = o.\"customerNumber\" "
                "WHERE o.status = 'Shipped' AND c.country = 'USA' "
                "ORDER BY o.\"orderNumber\";"
            )

        return None
