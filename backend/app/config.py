"""
Application configuration loaded from environment variables / .env file.
All settings have sensible defaults so the app starts without a .env present.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── GenAI ────────────────────────────────────────────────────
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    groq_api_key: str = ""
    # "openai" | "anthropic" | "groq" | "none"
    llm_provider: str = "none"
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-3-haiku-20240307"
    # Groq free tier model — openai/gpt-oss-20b is fast and available on free keys
    groq_model: str = "openai/gpt-oss-20b"

    # ── Scoring weights ──────────────────────────────────────────
    weight_keyword: float = 0.40
    weight_semantic: float = 0.40
    weight_skills: float = 0.20

    # ── Database ─────────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./resumelens.db"

    # ── Server ───────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    allowed_origins: str = "http://localhost:5173,http://localhost:4173"

    # ── Upload limits ────────────────────────────────────────────
    max_file_size_mb: int = 5

    # ── Startup behaviour ────────────────────────────────────────
    warmup_on_start: bool = True

    # ── Derived helpers ──────────────────────────────────────────
    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def max_file_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def llm_enabled(self) -> bool:
        if self.llm_provider == "openai":
            return bool(self.openai_api_key)
        if self.llm_provider == "anthropic":
            return bool(self.anthropic_api_key)
        if self.llm_provider == "groq":
            return bool(self.groq_api_key)
        return False


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()