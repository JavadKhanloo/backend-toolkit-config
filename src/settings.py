from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """
    Application-level configuration.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "FastAPI Application"
    environment: str = "development"
    debug: bool = False

    host: str = "0.0.0.0"
    port: int = 8000


@lru_cache
def get_settings() -> AppSettings:
    """
    Return a cached application settings instance.

    The settings are loaded only once during the application lifetime.
    """
    return AppSettings()