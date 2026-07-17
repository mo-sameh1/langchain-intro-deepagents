"""Environment-backed settings for model, tracing, and course demos."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Course settings loaded from environment variables or a local `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    model_provider: Literal["ollama", "groq"] = "ollama"

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "langgraph-coder"
    ollama_num_ctx: int = Field(default=32768, ge=4096)
    ollama_num_gpu: int = Field(default=32, ge=0)
    ollama_temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    ollama_keep_alive: str = "10m"
    ollama_validate_model: bool = False

    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"
    groq_temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    groq_max_tokens: int = Field(default=2048, ge=128)
    groq_timeout: float = Field(default=60.0, ge=5.0)
    groq_max_retries: int = Field(default=1, ge=0)

    langsmith_tracing: bool = False
    langchain_tracing_v2: bool = False
    langsmith_api_key: str | None = None
    langsmith_project: str = "langchain-intro-deepagents"
    langsmith_endpoint: str = "https://api.smith.langchain.com"
    langsmith_workspace_id: str | None = None

    anthropic_api_key: str | None = None
    openai_api_key: str | None = None
    google_api_key: str | None = None
    tavily_api_key: str | None = None
    github_client_id: str | None = None
    github_client_secret: str | None = None

    @field_validator(
        "groq_api_key",
        "langsmith_api_key",
        "langsmith_workspace_id",
        "anthropic_api_key",
        "openai_api_key",
        "google_api_key",
        "tavily_api_key",
        "github_client_id",
        "github_client_secret",
        mode="before",
    )
    @classmethod
    def normalize_blank_secret(cls, value: object) -> object:
        """Treat blank optional secret values as unset."""

        if isinstance(value, str) and not value.strip():
            return None
        return value


@lru_cache
def get_settings() -> Settings:
    """Return one validated settings instance per process."""

    return Settings()
