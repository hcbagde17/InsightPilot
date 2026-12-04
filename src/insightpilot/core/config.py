from functools import lru_cache
from typing import Literal
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    central configuration of the insightpilot app
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "InsightPilot API"

    environment: Literal["local", "testing", "staging", "production"] = "local"

    api_v1_prefix: str = "/v1"

    log_level: str = "INFO"

    database_url: SecretStr = SecretStr(
        "postgresql+psycopg://insightpilot:local_dev_only@localhost:5432/insightpilot"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Returns one cached settings instance.
    """
    return Settings()
