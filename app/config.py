"""Application settings, read from environment variables (and .env when present)."""

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_chat_model: str
    openai_embedding_model: str
    database_url: str
    handoff_similarity_threshold: float


@lru_cache
def get_settings() -> Settings:
    """Build settings once from the environment."""
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_chat_model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        database_url=os.getenv("DATABASE_URL", ""),
        handoff_similarity_threshold=float(os.getenv("HANDOFF_SIMILARITY_THRESHOLD", "0.75")),
    )
