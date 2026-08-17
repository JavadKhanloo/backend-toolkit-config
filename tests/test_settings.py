from pathlib import Path

import pytest
from pydantic import ValidationError

from src.settings import AppSettings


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