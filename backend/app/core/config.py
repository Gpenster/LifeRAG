from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    # Application configuration
    app_name: str = "LifeRAG"

    app_env: Literal[
        "development",
        "testing",
        "production",
    ] = "development"

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ] = "INFO"

    # OpenAI configuration
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-5.6-luna"

    # Retrieval configuration
    embedding_model: str = "all-MiniLM-L6-v2"

    chroma_db_dir: Path = Path("data/chroma")

    knowledge_base_dir: Path = Path("GP_Knowledge_Base")

    top_k: int = Field(
        default=12,
        ge=1,
        le=50,
    )

    # Database configuration
    database_url: SecretStr | None = None

    # Development and storage configuration
    mock_chat: bool = False
    database_enabled: bool = False

    session_secret: SecretStr | None = None

    @field_validator("chroma_db_dir", "knowledge_base_dir")
    @classmethod
    def resolve_project_paths(cls, value: Path) -> Path:
        if value.is_absolute():
            return value

        return (PROJECT_ROOT / value).resolve()

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


settings = Settings()
