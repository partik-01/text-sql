from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any

import psycopg2
from psycopg2.extras import RealDictCursor

from settings import get_settings
from validator import validate_select_only


@dataclass(frozen=True)
class SchemaSnapshot:
    tables: dict[str, list[dict[str, str]]]
    foreign_keys: list[dict[str, str]]

    def to_prompt_text(self) -> str:
        lines: list[str] = []
        for table_name in sorted(self.tables):
            columns = ", ".join(
                f"{column['column_name']} ({column['data_type']})" for column in self.tables[table_name]
            )
            lines.append(f"- {table_name}: {columns}")
        if self.foreign_keys:
            lines.append("Foreign keys:")
            for fk in self.foreign_keys:
                lines.append(
                    f"- {fk['table_name']}.{fk['column_name']} -> {fk['foreign_table_name']}.{fk['foreign_column_name']}"
                )
        return "\n".join(lines)


@dataclass(frozen=True)
class QueryResult:
    columns: list[str]
    rows: list[dict[str, Any]]

    @property
    def row_count(self) -> int:
        return len(self.rows)


def get_connection():
    settings = get_settings()
    return psycopg2.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
    )


def _jsonable(value: Any) -> Any:
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def _jsonable_row(row: dict[str, Any]) -> dict[str, Any]:
    return {key: _jsonable(value) for key, value in row.items()}


def get_schema_snapshot() -> SchemaSnapshot:
    tables: dict[str, list[dict[str, str]]] = {}
    foreign_keys: list[dict[str, str]] = []

    with get_connection() as connection:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT table_name, column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position;
                """
            )
            for row in cursor.fetchall():
                tables.setdefault(row["table_name"], []).append(
                    {"column_name": row["column_name"], "data_type": row["data_type"]}
                )

            cursor.execute(
                """
                SELECT
                    tc.table_name,
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints AS tc
                JOIN information_schema.key_column_usage AS kcu
                  ON tc.constraint_name = kcu.constraint_name
                 AND tc.table_schema = kcu.table_schema
                JOIN information_schema.constraint_column_usage AS ccu
                  ON ccu.constraint_name = tc.constraint_name
                 AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                  AND tc.table_schema = 'public'
                ORDER BY tc.table_name, kcu.column_name;
                """
            )
            foreign_keys = [dict(row) for row in cursor.fetchall()]

    return SchemaSnapshot(tables=tables, foreign_keys=foreign_keys)


def execute_select(sql: str) -> QueryResult:
    validate_select_only(sql)
    with get_connection() as connection:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql)
            rows = [
                _jsonable_row(dict(row))
                for row in cursor.fetchall()
            ]
            columns = [description[0] for description in cursor.description or []]
    return QueryResult(columns=columns, rows=rows)
