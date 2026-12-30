"""Application configuration loaded exclusively from environment variables."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent

# Load .env from backend dir or project root if present
for env_path in (BASE_DIR / ".env", PROJECT_ROOT / ".env"):
    if env_path.exists():
        load_dotenv(env_path)


class Settings:
    app_name: str = os.getenv("APP_NAME", "MSME Saathi AI")
    app_env: str = os.getenv("APP_ENV", "development")
    database_url: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(BASE_DIR / 'msme_saathi.db').as_posix()}",
    )
    cors_origins_raw: str = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    )

    llm_provider: str = os.getenv("LLM_PROVIDER", "demo").strip().lower()
    groq_api_key: str = os.getenv("GROQ_API_KEY", "").strip()
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
    groq_base_url: str = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip().rstrip("/")

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")

    use_chromadb: bool = os.getenv("USE_CHROMADB", "false").strip().lower() == "true"
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", str(BASE_DIR / "chroma_db"))

    est_input_cost_per_1m: float = float(os.getenv("EST_INPUT_COST_PER_1M", "0.59"))
    est_output_cost_per_1m: float = float(os.getenv("EST_OUTPUT_COST_PER_1M", "0.79"))

    session_secret: str = os.getenv("SESSION_SECRET", "").strip()
    session_ttl_hours: int = int(os.getenv("SESSION_TTL_HOURS", "24"))
    allow_demo_login: bool = (
        os.getenv("ALLOW_DEMO_LOGIN", "true" if os.getenv("APP_ENV", "development") != "production" else "false")
        .strip()
        .lower()
        == "true"
    )

    knowledge_base_path: Path = BASE_DIR / "knowledge_base" / "official_sources.json"

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

    def validate_production_security(self) -> None:
        """Fail fast in production if SESSION_SECRET is missing or weak."""
        if self.is_production and (not self.session_secret or len(self.session_secret) < 32):
            raise RuntimeError(
                "FATAL: SESSION_SECRET must be set to a strong secret (>= 32 characters) "
                "when APP_ENV=production."
            )

    @property
    def cors_origins(self) -> List[str]:
        # Never allow wildcard '*' with allow_credentials=True
        return [o.strip() for o in self.cors_origins_raw.split(",") if o.strip() and o.strip() != "*"]

    @property
    def effective_provider(self) -> str:
        """Falls back safely to demo mode if configured provider lacks an API key."""
        if self.llm_provider == "groq" and self.groq_api_key:
            return "groq"
        if self.llm_provider == "openai" and self.openai_api_key:
            return "openai"
        return "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()
