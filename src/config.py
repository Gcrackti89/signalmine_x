from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    gemini_fast_model: str = Field(
        default="gemini-3.5-flash-lite",
        validation_alias="GEMINI_FAST_MODEL",
    )
    gemini_reasoning_model: str = Field(
        default="gemini-3.8-flash",
        validation_alias="GEMINI_REASONING_MODEL",
    )
    gemini_allow_reasoning: bool = Field(
        default=True,
        validation_alias="GEMINI_ALLOW_REASONING",
    )
    gemini_max_output_tokens: int = Field(
        default=4096,
        ge=1,
        le=32768,
        validation_alias="GEMINI_MAX_OUTPUT_TOKENS",
    )
    gemini_temperature: float = Field(
        default=0.1,
        ge=0.0,
        le=2.0,
        validation_alias="GEMINI_TEMPERATURE",
    )
    max_model_calls_per_run: int = Field(
        default=8,
        ge=1,
        le=100,
        validation_alias="MAX_MODEL_CALLS_PER_RUN",
    )
    max_reflection_loops: int = Field(
        default=2,
        ge=0,
        le=10,
        validation_alias="MAX_REFLECTION_LOOPS",
    )
    enable_sqlite_cache: bool = Field(default=True, validation_alias="ENABLE_SQLITE_CACHE")
    cache_db_path: Path = Field(
        default=Path("data/cache.sqlite"),
        validation_alias="CACHE_DB_PATH",
    )
    checkpoint_db_path: Path = Field(
        default=Path("data/checkpoints.sqlite"),
        validation_alias="CHECKPOINT_DB_PATH",
    )
    app_db_path: Path = Field(
        default=Path("data/signalmine.sqlite"),
        validation_alias="APP_DB_PATH",
    )
    enable_public_web: bool = Field(default=False, validation_alias="ENABLE_PUBLIC_WEB")
    pii_redaction_enabled: bool = Field(
        default=True,
        validation_alias="PII_REDACTION_ENABLED",
    )

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def normalize_api_key(cls, value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None

    @field_validator("gemini_fast_model", "gemini_reasoning_model")
    @classmethod
    def reject_blank_model_ids(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("model IDs cannot be blank")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
