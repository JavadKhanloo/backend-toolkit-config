from pathlib import Path

import pytest
from pydantic import ValidationError

from src.settings import AppSettings, Environment, get_settings

def test_default_app_config():
    settings = AppSettings(
        database={
            "url": "postgresql://localhost/test",
        },
        security={
            "jwt_secret": "test-secret",
        },
    )

    assert settings.app.name == "FastAPI Application"
    assert settings.app.environment == Environment.DEVELOPMENT
    assert settings.app.debug is False

def test_server_config():
    settings = AppSettings(
        database={
            "url": "postgresql://localhost/test",
        },
        security={
            "jwt_secret": "test-secret",
        },
    )

    assert settings.server.host == "0.0.0.0"
    assert settings.server.port == 8000   
    

def test_database_config():
    settings = AppSettings(
        database={
            "url": "postgresql://localhost/test",
            "pool_size": 20,
            "max_overflow": 30,
            "echo": True,
        },
        security={
            "jwt_secret": "test-secret",
        },
    )

    assert settings.database.url == "postgresql://localhost/test"
    assert settings.database.pool_size == 20
    assert settings.database.max_overflow == 30
    assert settings.database.echo is True     


def test_security_config():
    settings = AppSettings(
        database={
            "url": "postgresql://localhost/test",
        },
        security={
            "jwt_secret": "super-secret",
            "access_token_expire_minutes": 60,
        },
    )

    assert settings.security.jwt_secret == "super-secret"
    assert settings.security.access_token_expire_minutes == 60


def test_nested_environment_variables(monkeypatch):
    monkeypatch.setenv(
        "DATABASE__URL",
        "postgresql://localhost/test",
    )

    monkeypatch.setenv(
        "DATABASE__POOL_SIZE",
        "20",
    )

    monkeypatch.setenv(
        "DATABASE__MAX_OVERFLOW",
        "30",
    )

    monkeypatch.setenv(
        "DATABASE__ECHO",
        "true",
    )

    monkeypatch.setenv(
        "SECURITY__JWT_SECRET",
        "test-secret",
    )

    monkeypatch.setenv(
        "SECURITY__ACCESS_TOKEN_EXPIRE_MINUTES",
        "60",
    )

    settings = AppSettings()

    assert settings.database.url == "postgresql://localhost/test"
    assert settings.database.pool_size == 20
    assert settings.database.max_overflow == 30
    assert settings.database.echo is True

    assert settings.security.jwt_secret == "test-secret"
    assert settings.security.access_token_expire_minutes == 60


def test_environment_from_environment_variable(monkeypatch):
    monkeypatch.setenv(
        "DATABASE__URL",
        "postgresql://localhost/test",
    )

    monkeypatch.setenv(
        "SECURITY__JWT_SECRET",
        "test-secret",
    )

    monkeypatch.setenv(
        "APP__ENVIRONMENT",
        "production",
    )

    settings = AppSettings()

    assert settings.app.environment == Environment.PRODUCTION   


def test_invalid_environment(monkeypatch):
    monkeypatch.setenv(
        "DATABASE__URL",
        "postgresql://localhost/test",
    )

    monkeypatch.setenv(
        "SECURITY__JWT_SECRET",
        "test-secret",
    )

    monkeypatch.setenv(
        "APP__ENVIRONMENT",
        "banana",
    )

    with pytest.raises(ValidationError):
        AppSettings()


def test_database_is_required():
    with pytest.raises(ValidationError):
        AppSettings(
            security={
                "jwt_secret": "test-secret",
            },
        )                  


def test_invalid_port():
    with pytest.raises(ValidationError):
        AppSettings(
            server={
                "port": 70000,
            },
            database={
                "url": "postgresql://localhost/test",
            },
            security={
                "jwt_secret": "test-secret",
            },
        )        


def test_invalid_database_pool_size():
    with pytest.raises(ValidationError):
        AppSettings(
            database={
                "url": "postgresql://localhost/test",
                "pool_size": 0,
            },
            security={
                "jwt_secret": "test-secret",
            },
        )    


def test_boolean_parsing(monkeypatch):
    monkeypatch.setenv(
        "DATABASE__URL",
        "postgresql://localhost/test",
    )

    monkeypatch.setenv(
        "DATABASE__ECHO",
        "true",
    )

    monkeypatch.setenv(
        "SECURITY__JWT_SECRET",
        "test-secret",
    )

    settings = AppSettings()

    assert settings.database.echo is True


def test_get_settings_is_cached(monkeypatch):
    monkeypatch.setenv(
        "DATABASE__URL",
        "postgresql://localhost/test",
    )

    monkeypatch.setenv(
        "SECURITY__JWT_SECRET",
        "test-secret",
    )

    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second

    get_settings.cache_clear()              