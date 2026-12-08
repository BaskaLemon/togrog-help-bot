from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_CONTENT = Path(__file__).resolve().parents[2] / "content"


class Settings(BaseSettings):
    """Read from environment variables (or a .env file). Every value has a safe default."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    content_dir: Path = DEFAULT_CONTENT
    # Without a key the bot still works: it answers by quoting the best-matching help article.
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-haiku-5-5"
    top_k: int = Field(default=3, ge=1, le=10)
    # Below this BM25 score the bot says it doesn't know instead of guessing.
    min_score: float = Field(default=2.0, ge=0)
    cors_origins: list[str] = ["http://localhost:3002"]
