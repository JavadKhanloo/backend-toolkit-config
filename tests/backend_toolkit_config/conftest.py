import pytest

from backend_toolkit_config import get_settings


@pytest.fixture(autouse=True)
def isolate_settings_from_project_env(tmp_path, monkeypatch):
    """Keep local .env from leaking into settings tests."""
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
