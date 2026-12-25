"""Settings come from the environment, and a bad one stops the app with a clear message."""

import pytest

from app.core.settings import ConfigurationError, Environment, LogLevel, load_settings


def test_settings_come_from_environment_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "production")
    monkeypatch.setenv("GRANTED_LOG_LEVEL", "WARNING")
    settings = load_settings()
    assert settings.environment is Environment.PRODUCTION
    assert settings.log_level is LogLevel.WARNING


def test_a_missing_setting_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GRANTED_ENVIRONMENT", raising=False)
    with pytest.raises(ConfigurationError, match="GRANTED_ENVIRONMENT: Field required"):
        load_settings()


def test_a_wrong_value_is_never_repeated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "hunter2")
    with pytest.raises(ConfigurationError) as caught:
        load_settings()
    assert "GRANTED_ENVIRONMENT" in str(caught.value)
    assert "hunter2" not in str(caught.value)
    assert caught.value.__context__ is None
