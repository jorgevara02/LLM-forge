from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import AfterValidator, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.utils.path import get_project_root


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


ManagedDir = Annotated[Path, AfterValidator(_ensure_dir)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    models_root_dir: ManagedDir = get_project_root() / "data" / "models"
    hf_token: SecretStr | None = None
    db_url: str = f"sqlite:///{get_project_root() / 'data' / 'llm_forge.db'}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
