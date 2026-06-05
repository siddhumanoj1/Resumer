from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Resume Screening Assistant"
    environment: str = "development"
    database_url: str = Field(
        default="postgresql+psycopg2://resumer:resumer@localhost:5432/resumer",
        validation_alias="DATABASE_URL",
    )

    ai_provider: Literal["openai", "anthropic"] = Field(default="openai", validation_alias="AI_PROVIDER")
    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    chat_model: str = Field(default="gpt-4o", validation_alias="CHAT_MODEL")
    embedding_model: str = Field(default="text-embedding-3-small", validation_alias="EMBEDDING_MODEL")
    embedding_dimensions: int = Field(default=1536, validation_alias="EMBEDDING_DIMENSIONS")

    google_sheet_id: str | None = Field(default=None, validation_alias="GOOGLE_SHEET_ID")
    google_credentials_path: Path | None = Field(default=None, validation_alias="GOOGLE_CREDENTIALS_PATH")
    google_sheet_name: str = Field(default="Candidates", validation_alias="GOOGLE_SHEET_NAME")

    upload_dir: Path = Field(default=Path("uploads"), validation_alias="UPLOAD_DIR")
    max_upload_mb: int = Field(default=20, validation_alias="MAX_UPLOAD_MB")
    rag_top_k: int = Field(default=6, validation_alias="RAG_TOP_K")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
