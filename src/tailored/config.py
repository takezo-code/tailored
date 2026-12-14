from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DATA_DIR = Path.home() / ".tailored"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TAILORED_")

    database_url: str = f"sqlite:///{(DATA_DIR / 'tailored.db').as_posix()}"
    public_url: str = "http://localhost:8000"
    output_dir: Path = Path.home() / "Downloads"
    source_dir: Path | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
