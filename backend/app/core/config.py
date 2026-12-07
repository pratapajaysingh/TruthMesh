"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = Field(..., description="PostgreSQL connection URL")

    # Supabase Auth
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_jwks_url: str = Field(..., description="Supabase JWKS endpoint")
    supabase_issuer: str = Field(..., description="JWT issuer")
    supabase_audience: str = Field(default="authenticated", description="JWT audience")

    # LLM
    gemini_api_key: str = Field(..., description="Gemini API key")
    gemini_model: str = Field(default="gemini-1.5-flash", description="Gemini model name")

    # External APIs
    crossref_mailto: str = Field(..., description="Email for Crossref API")
    openalex_mailto: str = Field(..., description="Email for OpenAlex API")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:5173"],
        description="Allowed CORS origins",
    )

    # Worker
    worker_poll_interval: int = Field(default=2, description="Worker poll interval in seconds")
    job_timeout_seconds: int = Field(default=300, description="Job timeout in seconds")
    max_retries: int = Field(default=3, description="Max retries for failed jobs")

    # App
    app_env: str = Field(default="development", description="Environment")
    log_level: str = Field(default="INFO", description="Log level")

    # Limits
    max_file_size_mb: int = Field(default=10, description="Max file size in MB")
    max_pages: int = Field(default=50, description="Max pages per PDF")
    max_claims: int = Field(default=50, description="Max claims per job")
    max_text_chars: int = Field(default=500_000, description="Max text characters")


settings = Settings()