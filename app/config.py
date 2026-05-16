from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    artifacts_dir: Path = Field(default=Path("data/artifacts"), alias="ARTIFACTS_DIR")
    public_base_url: str = Field(default="", alias="PUBLIC_BASE_URL")
    download_timeout_seconds: int = Field(default=600, alias="DOWNLOAD_TIMEOUT_SECONDS")
    apkeep_bin: str = Field(default="apkeep", alias="APKEEP_BIN")
    google_play_email: str | None = Field(default=None, alias="GOOGLE_PLAY_EMAIL")
    google_play_aas_token: str | None = Field(default=None, alias="GOOGLE_PLAY_AAS_TOKEN")


def get_settings() -> Settings:
    return Settings()
