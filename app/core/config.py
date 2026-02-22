from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Job Intelligence Automation System"

    # ── Database ──────────────────────────────────────────
    # Full asyncpg URL exposed by Supabase under Project Settings → Database
    DATABASE_URL: str

    # ── Supabase REST client ──────────────────────────────
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""

    # ── Celery / Redis ────────────────────────────────────
    REDIS_URL: str
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str

    # ── SMTP email ────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAIL_FROM: str = "noreply@example.com"

    # ── Telegram ──────────────────────────────────────────
    TELEGRAM_BOT_TOKEN: Optional[str] = None

    # ── AI Model ─────────────────────────────────────────
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
