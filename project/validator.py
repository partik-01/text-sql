from __future__ import annotations

import re

DANGEROUS_KEYWORDS = (
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "create",
    "grant",
    "revoke",
    "copy",
    "call",
    "execute",
    "merge",
    "vacuum",
    "analyze",
)

_COMMENT_PATTERN = re.compile(r"--.*?$|/\*.*?\*/", re.MULTILINE | re.DOTALL)


class SQLValidationError(ValueError):
    pass


def strip_comments(sql: str) -> str:
    return re.sub(_COMMENT_PATTERN, "", sql)


def normalize_sql(sql: str) -> str:
    cleaned = strip_comments(sql).strip()
    cleaned = cleaned.rstrip(";").strip()
    return re.sub(r"\s+", " ", cleaned)


def validate_select_only(sql: str) -> None:
    cleaned = strip_comments(sql).strip()
    if not cleaned:
        raise SQLValidationError("SQL is empty")

    statement = cleaned.rstrip(";").strip()
    if not statement:
        raise SQLValidationError("SQL is empty after normalization")

    if statement.count(";") > 0:
        raise SQLValidationError("Only one SQL statement is allowed")

    if not re.match(r"^(SELECT|WITH)\b", statement, flags=re.IGNORECASE):
        raise SQLValidationError("Only SELECT queries are allowed")

    if re.search(r"\b(" + "|".join(DANGEROUS_KEYWORDS) + r")\b", statement, flags=re.IGNORECASE):
        raise SQLValidationError("Unsafe SQL keyword detected")
