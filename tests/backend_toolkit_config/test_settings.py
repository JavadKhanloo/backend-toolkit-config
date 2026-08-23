import pytest
from pydantic import ValidationError

from backend_toolkit_config import AppSettings, Environment, get_settings


def _settings(**kwargs) -> AppSettings:
    kwargs.setdefault("database", {"url": "postgresql://localhost/test"})
    return AppSettings(**kwargs)


def test_default_app_config():
    settings = _settings()

    assert settings.app.name == "FastAPI Application"
    assert settings.app.environment == Environment.DEVELOPMENT
    assert settings.app.debug is False


def test_server_config():
    settings = _settings()

    assert settings.server.host == "0.0.0.0"
    assert settings.server.port == 8000


def test_database_config():
    settings = _settings(
        database={
            "url": "postgresql://localhost/test",
            "pool_size": 20,
            "max_overflow": 30,
            "echo": True,
        },
    )

    assert settings.database.url == "postgresql://localhost/test"
    assert settings.database.pool_size == 20
    assert settings.database.max_overflow == 30
    assert settings.database.echo is True
    assert settings.database.models == "app.models"
    assert settings.database.migrations_dir == "alembic"
    assert settings.database.run_migrations is False


def test_auth_config_defaults():
    settings = _settings()

    assert settings.auth.backend == "keycloak"
    assert settings.auth.server_url == "http://localhost:8080"
    assert settings.auth.realm == "app"
    assert settings.auth.client_id == "backend"
    assert settings.auth.client_secret is None
    assert settings.auth.verify_audience is False
    assert settings.auth.algorithms == "RS256"
    assert settings.auth.timeout == 10.0
    assert settings.auth.admin_role == "admin"
    assert settings.auth.admin_username is None
    assert settings.auth.admin_realm == "master"


def test_auth_config_from_nested_environment(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("AUTH__SERVER_URL", "http://keycloak:8080")
    monkeypatch.setenv("AUTH__PUBLIC_URL", "http://localhost:8080")
    monkeypatch.setenv("AUTH__REALM", "app")
    monkeypatch.setenv("AUTH__CLIENT_ID", "backend")
    monkeypatch.setenv("AUTH__CLIENT_SECRET", "backend-secret")
    monkeypatch.setenv("AUTH__VERIFY_AUDIENCE", "false")
    monkeypatch.setenv("AUTH__ADMIN_USERNAME", "admin")
    monkeypatch.setenv("AUTH__ADMIN_PASSWORD", "admin")
    monkeypatch.setenv("AUTH__ADMIN_ROLE", "admin")

    settings = AppSettings()

    assert settings.auth.server_url == "http://keycloak:8080"
    assert settings.auth.public_url == "http://localhost:8080"
    assert settings.auth.realm == "app"
    assert settings.auth.client_id == "backend"
    assert settings.auth.client_secret == "backend-secret"
    assert settings.auth.admin_username == "admin"
    assert settings.auth.admin_password == "admin"
    assert settings.auth.admin_role == "admin"


def test_nested_environment_variables(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("DATABASE__POOL_SIZE", "20")
    monkeypatch.setenv("DATABASE__MAX_OVERFLOW", "30")
    monkeypatch.setenv("DATABASE__ECHO", "true")
    monkeypatch.setenv("DATABASE__MODELS", "app.models")
    monkeypatch.setenv("DATABASE__RUN_MIGRATIONS", "true")
    monkeypatch.setenv("AUTH__CLIENT_SECRET", "test-secret")

    settings = AppSettings()

    assert settings.database.url == "postgresql://localhost/test"
    assert settings.database.pool_size == 20
    assert settings.database.max_overflow == 30
    assert settings.database.echo is True
    assert settings.database.models == "app.models"
    assert settings.database.run_migrations is True
    assert settings.auth.client_secret == "test-secret"


def test_environment_from_environment_variable(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("APP__ENVIRONMENT", "production")

    settings = AppSettings()

    assert settings.app.environment == Environment.PRODUCTION


def test_invalid_environment(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("APP__ENVIRONMENT", "banana")

    with pytest.raises(ValidationError):
        AppSettings()


def test_database_is_required():
    with pytest.raises(ValidationError):
        AppSettings()


def test_invalid_port():
    with pytest.raises(ValidationError):
        _settings(server={"port": 70000})


def test_invalid_database_pool_size():
    with pytest.raises(ValidationError):
        _settings(
            database={
                "url": "postgresql://localhost/test",
                "pool_size": 0,
            },
        )


def test_boolean_parsing(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("DATABASE__ECHO", "true")

    settings = AppSettings()

    assert settings.database.echo is True


def test_logging_config_defaults():
    settings = _settings()

    assert settings.logging.level == "INFO"
    assert settings.logging.environment == "development"
    assert settings.logging.colors is True
    assert settings.logging.console is True
    assert settings.logging.file is None
    assert settings.logging.file_max_bytes == 10 * 1024 * 1024
    assert settings.logging.file_backup_count == 5


def test_logging_config_from_nested_environment(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("LOGGING__LEVEL", "DEBUG")
    monkeypatch.setenv("LOGGING__ENVIRONMENT", "production")
    monkeypatch.setenv("LOGGING__COLORS", "false")
    monkeypatch.setenv("LOGGING__CONSOLE", "true")
    monkeypatch.setenv("LOGGING__FILE", "logs/app.log")
    monkeypatch.setenv("LOGGING__FILE_MAX_BYTES", "2048")
    monkeypatch.setenv("LOGGING__FILE_BACKUP_COUNT", "2")

    settings = AppSettings()

    assert settings.logging.level == "DEBUG"
    assert settings.logging.environment == "production"
    assert settings.logging.colors is False
    assert settings.logging.console is True
    assert settings.logging.file == "logs/app.log"
    assert settings.logging.file_max_bytes == 2048
    assert settings.logging.file_backup_count == 2


def test_pagination_config_defaults():
    settings = _settings()

    assert settings.page.default_page_size == 20
    assert settings.page.max_page_size == 100


def test_pagination_config_from_nested_environment(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("PAGE__DEFAULT_PAGE_SIZE", "15")
    monkeypatch.setenv("PAGE__MAX_PAGE_SIZE", "40")

    settings = AppSettings()

    assert settings.page.default_page_size == 15
    assert settings.page.max_page_size == 40


def test_storage_config_defaults():
    settings = _settings()

    assert settings.storage.backend == "file"
    assert settings.storage.root == "./storage"
    assert settings.storage.bucket == "app"
    assert settings.storage.endpoint_url is None
    assert settings.storage.use_ssl is False
    assert settings.storage.presign_expires == 3600
    assert settings.storage.create_bucket is False


def test_storage_config_from_nested_environment(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")
    monkeypatch.setenv("STORAGE__BACKEND", "s3")
    monkeypatch.setenv("STORAGE__BUCKET", "uploads")
    monkeypatch.setenv("STORAGE__ENDPOINT_URL", "http://localhost:9000")
    monkeypatch.setenv("STORAGE__ACCESS_KEY", "minioadmin")
    monkeypatch.setenv("STORAGE__SECRET_KEY", "minioadmin")
    monkeypatch.setenv("STORAGE__CREATE_BUCKET", "true")

    settings = AppSettings()

    assert settings.storage.backend == "s3"
    assert settings.storage.bucket == "uploads"
    assert settings.storage.endpoint_url == "http://localhost:9000"
    assert settings.storage.access_key == "minioadmin"
    assert settings.storage.secret_key == "minioadmin"
    assert settings.storage.create_bucket is True


def test_invalid_storage_presign_expires():
    with pytest.raises(ValidationError):
        _settings(storage={"presign_expires": 0})


def test_invalid_auth_timeout():
    with pytest.raises(ValidationError):
        _settings(auth={"timeout": -1})


def test_get_settings_is_cached(monkeypatch):
    monkeypatch.setenv("DATABASE__URL", "postgresql://localhost/test")

    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second

    get_settings.cache_clear()
