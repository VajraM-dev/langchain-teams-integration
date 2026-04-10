import os
import pytest


def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("MICROSOFT_APP_ID", "test-app-id")
    monkeypatch.setenv("MICROSOFT_APP_PASSWORD", "test-app-password")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key")
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/testdb")
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

    from app.config import Settings

    s = Settings()  # no explicit args — must load from env
    assert s.microsoft_app_id == "test-app-id"
    assert s.microsoft_app_password == "test-app-password"
    assert s.anthropic_api_key == "test-api-key"
    assert s.anthropic_model == "claude-sonnet-4-6"
    assert s.database_url == "postgresql://localhost/testdb"


def test_settings_default_model(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)

    from app.config import Settings

    # Construct with _env_file=None to ignore .env and test the code default
    s = Settings(
        _env_file=None,
        microsoft_app_id="x",
        microsoft_app_password="x",
        anthropic_api_key="x",
        database_url="postgresql://localhost/db",
    )
    assert s.anthropic_model == "claude-sonnet-4-6"
