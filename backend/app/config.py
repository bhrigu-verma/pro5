from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration – every value can be overridden via env vars or .env."""

    app_name: str = "ParikshaMitra – AI UPSC Tutor"
    debug: bool = True

    # ── Database ──────────────────────────────────────────────────────────
    database_url: str = "sqlite:///./pariksha_mitra.db"

    # ── Auth / JWT ────────────────────────────────────────────────────────
    secret_key: str = "CHANGE-ME-to-a-random-64-char-string"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 1 day
    refresh_token_expire_minutes: int = 60 * 24 * 30  # 30 days

    # ── LLM ───────────────────────────────────────────────────────────────
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.4
    llm_max_tokens: int = 2048

    # ── Misc ──────────────────────────────────────────────────────────────
    default_timezone: str = "Asia/Kolkata"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    free_tier_daily_questions: int = 30
    subscription_monthly_inr: int = 299
    subscription_yearly_inr: int = 2499

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
