from decimal import Decimal
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Interview Reflection API"
    app_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    app_env: str = "development"
    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/interview_reflection"
    )
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    llm_provider: Literal["mock", "bailian"] = "mock"
    llm_model: str = "deepseek-v4.1-flash-1214"
    llm_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    dashscope_api_key: str | None = None
    llm_timeout_seconds: float = 60.0
    llm_max_output_tokens: int = 4096
    llm_diagnosis_max_output_tokens: int = 8192
    llm_transcript_review_max_output_tokens: int = 8192
    llm_input_price_per_million: Decimal = Decimal("2")
    llm_output_price_per_million: Decimal = Decimal("8")
    asr_model: str = "qwen3-asr-flash"
    asr_timeout_seconds: float = 90.0
    asr_max_audio_bytes: int = 10_000_000
    asr_price_per_second: Decimal = Decimal("0.00022")
    audio_storage_dir: str = "runtime/audio"
    audio_chunk_seconds: int = 200
    audio_max_chunks: int = 4
    audio_max_bytes: int = 100_000_000
    max_model_calls_per_session: int = Field(default=5, ge=0)
    max_model_cost_per_session: Decimal = Field(default=Decimal("1"), ge=0)
    total_demo_budget: Decimal = Field(default=Decimal("20"), ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
