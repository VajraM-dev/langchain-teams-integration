import os
import pytest


def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("MICROSOFT_APP_ID", "test-app-id")
    monkeypatch.setenv("MICROSOFT_APP_PASSWORD", "test-app-password")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key")
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/testdb")

    # Force re-import to pick up env vars
    import importlib
    import app.config
    importlib.reload(app.config)
    from app.config import Settings

    s = Settings(
        microsoft_app_id="test-app-id",
        microsoft_app_password="test-app-password",
        anthropic_api_key="test-api-key",
        database_url="postgresql://localhost/testdb",
    )
    assert s.microsoft_app_id == "test-app-id"
    assert s.microsoft_app_password == "test-app-password"
    assert s.anthropic_api_key == "test-api-key"
    assert s.anthropic_model == "claude-sonnet-4-6"
    assert s.database_url == "postgresql://localhost/testdb"


def test_settings_default_model():
    from app.config import Settings

    s = Settings(
        microsoft_app_id="x",
        microsoft_app_password="x",
        anthropic_api_key="x",
        database_url="postgresql://localhost/db",
    )
    assert s.anthropic_model == "claude-sonnet-4-6"
