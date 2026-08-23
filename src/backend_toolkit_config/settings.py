from enum import StrEnum
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"


class AppConfig(BaseModel):
    name: str = "FastAPI Application"
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False


class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = Field(default=8000, ge=1, le=65535)


class DatabaseConfig(BaseModel):
    url: str
    pool_size: int = Field(default=5, ge=1)
    max_overflow: int = Field(default=10, ge=0)
    echo: bool = False
    models: str = "app.models"
    migrations_dir: str = "alembic"
    run_migrations: bool = False


class AuthConfig(BaseModel):
    backend: str = "keycloak"
    server_url: str = "http://localhost:8080"
    public_url: str | None = None
    realm: str = "app"
    client_id: str = "backend"
    client_secret: str | None = None
    audience: str | None = None
    issuer: str | None = None
    verify_audience: bool = False
    algorithms: str = "RS256"
    scope: str = "openid profile email"
    timeout: float = Field(default=10.0, ge=0)
    admin_role: str = "admin"
    admin_username: str | None = None
    admin_password: str | None = None
    admin_realm: str = "master"
    admin_client_id: str | None = None
    admin_client_secret: str | None = None


class LoggingConfig(BaseModel):
    level: str = "INFO"
    environment: Literal["development", "production"] = "development"
    colors: bool = True
    console: bool = True
    file: str | None = None
    file_max_bytes: int = Field(default=10 * 1024 * 1024, ge=1)
    file_backup_count: int = Field(default=5, ge=0)


class PaginationConfig(BaseModel):
    default_page_size: int = Field(default=20, ge=1)
    max_page_size: int = Field(default=100, ge=1)


class StorageConfig(BaseModel):
    backend: str = "file"
    root: str = "./storage"
    bucket: str = "app"
    endpoint_url: str | None = None
    access_key: str | None = None
    secret_key: str | None = None
    region: str = "us-east-1"
    use_ssl: bool = False
    public_url: str | None = None
    presign_expires: int = Field(default=3600, ge=1)
    create_bucket: bool = False


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__",
        extra="ignore",
    )

    app: AppConfig = AppConfig()

    server: ServerConfig = ServerConfig()

    database: DatabaseConfig

    auth: AuthConfig = AuthConfig()

    logging: LoggingConfig = LoggingConfig()

    storage: StorageConfig = StorageConfig()

    page: PaginationConfig = PaginationConfig()


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
