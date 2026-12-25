"""Settings come from the environment, and a bad one stops the app with a clear message."""

import pytest

from app.core.settings import ConfigurationError, Environment, LogLevel, load_settings

URL = "postgresql+psycopg://user:hunter2@localhost/granted"


@pytest.fixture(autouse=True)
def database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_DATABASE_URL", URL)


def test_settings_come_from_environment_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "production")
    monkeypatch.setenv("GRANTED_LOG_LEVEL", "WARNING")
    settings = load_settings()
    assert settings.environment is Environment.PRODUCTION
    assert settings.log_level is LogLevel.WARNING
    assert settings.database_url.get_secret_value() == URL


@pytest.mark.parametrize("environment", ["development", "test"])
def test_a_preview_is_allowed_while_developing(
    monkeypatch: pytest.MonkeyPatch, environment: str
) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", environment)
    assert load_settings().preview_verified is False
    monkeypatch.setenv("GRANTED_PREVIEW_VERIFIED", "true")
    assert load_settings().preview_verified is True


def test_production_refuses_to_start_with_a_preview(monkeypatch: pytest.MonkeyPatch) -> None:
    """Students only ever see what the owner has published (ADR 0006)."""
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "production")
    monkeypatch.setenv("GRANTED_PREVIEW_VERIFIED", "true")
    with pytest.raises(ConfigurationError, match="GRANTED_PREVIEW_VERIFIED"):
        load_settings()


def test_printing_the_settings_hides_the_password(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "test")
    assert "hunter2" not in repr(load_settings())


def test_the_database_url_must_name_the_driver(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "test")
    monkeypatch.setenv("GRANTED_DATABASE_URL", "postgres://user:hunter2@localhost/granted")
    with pytest.raises(ConfigurationError, match="GRANTED_DATABASE_URL: .* must start") as caught:
        load_settings()
    assert "hunter2" not in str(caught.value)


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
