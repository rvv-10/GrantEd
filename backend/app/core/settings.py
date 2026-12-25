"""Settings, read from environment variables once at start-up."""

from enum import StrEnum

from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Settings(BaseSettings):
    """GRANTED_ENVIRONMENT has no default, so nobody runs production settings by accident."""

    model_config = SettingsConfigDict(env_prefix="GRANTED_", frozen=True)

    environment: Environment
    log_level: LogLevel = LogLevel.INFO


class ConfigurationError(RuntimeError):
    """The app can't start with these environment variables."""


def load_settings() -> Settings:
    """Read the settings, or name the wrong variables. Values are left out: one may be a secret."""
    try:
        return Settings()
    except ValidationError as exc:
        problems = [
            f"GRANTED_{str(error['loc'][0]).upper()}: {error['msg']}"
            for error in exc.errors(include_input=False, include_url=False)
        ]
    # Raised outside the except block so the original error, which holds the values, isn't attached.
    raise ConfigurationError("Fix these environment variables: " + "; ".join(problems))
