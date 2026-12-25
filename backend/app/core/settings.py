"""Settings, read from environment variables once at start-up."""

from enum import StrEnum

from pydantic import SecretStr, ValidationError, ValidationInfo, field_validator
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
    database_url: SecretStr  # holds the password, so printing the settings shows ********
    log_level: LogLevel = LogLevel.INFO
    # Shows verified records nobody has approved for students yet. Never in production (ADR 0006).
    preview_verified: bool = False

    @field_validator("database_url")
    @classmethod
    def name_the_driver(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().startswith("postgresql+psycopg://"):
            raise ValueError("must start with postgresql+psycopg://")
        return value

    @field_validator("preview_verified")
    @classmethod
    def never_preview_in_production(cls, value: bool, info: ValidationInfo) -> bool:
        if value and info.data.get("environment") not in (
            Environment.DEVELOPMENT,
            Environment.TEST,
        ):
            raise ValueError("can only be true in development or test")
        return value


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
