from pathlib import Path

import pytest
from pydantic import ValidationError

from src.settings import AppSettings, Environment


def test_default_settings():
    settings = AppSettings()

    assert settings.app_name == "FastAPI Application"
    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.host == "0.0.0.0"
    assert settings.port == 8000


def test_settings_from_environment(monkeypatch):
    monkeypatch.setenv("APP_NAME", "Test API")
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("PORT", "9000")

    settings = AppSettings()

    assert settings.app_name == "Test API"
    assert settings.environment == "testing"
    assert settings.debug is True
    assert settings.port == 9000


def test_environment_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("PORT", "9001")

    settings = AppSettings()

    assert settings.port == 9001


def test_boolean_environment_variable(monkeypatch):
    monkeypatch.setenv("DEBUG", "true")

    settings = AppSettings()

    assert settings.debug is True


def test_invalid_port(monkeypatch):
    monkeypatch.setenv("PORT", "not-a-number")

    with pytest.raises(ValidationError):
        AppSettings()


def test_extra_environment_variables_are_ignored(monkeypatch):
    monkeypatch.setenv("SOME_UNKNOWN_VARIABLE", "something")

    settings = AppSettings()
    assert settings.app_name == "FastAPI Application"


def test_settings_from_env_file(tmp_path: Path):
    env_file = tmp_path / ".env"

    env_file.write_text(
        "\n".join(
            [
                "APP_NAME=Env File API",
                "ENVIRONMENT=testing",
                "DEBUG=true",
                "HOST=127.0.0.1",
                "PORT=9100",
            ]
        ),
        encoding="utf-8",
    )

    class TestSettings(AppSettings):
        model_config = {
            **AppSettings.model_config,
            "env_file": env_file,
        }

    settings = TestSettings()

    assert settings.app_name == "Env File API"
    assert settings.environment == "testing"
    assert settings.debug is True
    assert settings.host == "127.0.0.1"
    assert settings.port == 9100


def test_environment_enum(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")

    settings = AppSettings()

    assert settings.environment == Environment.PRODUCTION

def test_get_settings_is_cached():
    from src.settings import get_settings

    first = get_settings()
    second = get_settings()

    assert first is second    