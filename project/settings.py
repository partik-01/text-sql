from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = PROJECT_ROOT.parent


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    return default if value is None or value.strip() == "" else value.strip()


@dataclass(frozen=True)
class Settings:
    db_host: str = field(default_factory=lambda: _env("DATABASE_HOST", _env("POSTGRES_HOST", "localhost")))
    db_port: int = field(default_factory=lambda: int(_env("DATABASE_PORT", _env("POSTGRES_PORT", "5432"))))
    db_name: str = field(default_factory=lambda: _env("DATABASE_NAME", _env("POSTGRES_DB", "appdb")))
    db_user: str = field(default_factory=lambda: _env("DATABASE_USER", _env("POSTGRES_USER", "appuser")))
    db_password: str = field(default_factory=lambda: _env("DATABASE_PASSWORD", _env("POSTGRES_PASSWORD", "apppass")))
    gemini_api_key: str = field(default_factory=lambda: _env("GEMINI_API_KEY", ""))
    gemini_model: str = field(default_factory=lambda: _env("GEMINI_MODEL", "gemini-1.5-flash"))
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "gemini"))
    log_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "logs")
    prompts_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "prompts")
    gold_sql_path: Path = field(default_factory=lambda: PROJECT_ROOT / "sql_answers.sql")
    questions_path: Path = field(default_factory=lambda: WORKSPACE_ROOT / "sql_questions_only.csv")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.log_dir.mkdir(parents=True, exist_ok=True)
    return settings
