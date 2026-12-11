from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TAILORED_")

    database_url: str = "postgresql+psycopg://tailored:tailored@localhost:5435/tailored"
    storage_dir: Path = Path("data")


@lru_cache
def get_settings() -> Settings:
    return Settings()
