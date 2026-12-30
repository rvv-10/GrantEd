"""Settings, read from environment variables once at start-up."""

from enum import StrEnum
from urllib.parse import urlsplit

from pydantic import SecretStr, ValidationError, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LOCAL_PASSWORD = "local-only"  # the one in docker-compose.yml and README.md


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    STAGING = "staging"  # the real server before launch: a preview, with the whole site locked
    PRODUCTION = "production"


# In both, Caddy keeps students away from anything unpublished (infrastructure/caddy/Caddyfile).
ON_A_SERVER = (Environment.STAGING, Environment.PRODUCTION)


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
    # Where Caddy serves the website. Only used to check that a public site has safe settings.
    site_address: str = ""
    # Shows verified records nobody has approved for students yet. Never in production (ADR 0006).
    preview_verified: bool = False

    @field_validator("database_url")
    @classmethod
    def name_the_driver(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().startswith("postgresql+psycopg://"):
            raise ValueError("must start with postgresql+psycopg://")
        return value

    @field_validator("database_url")
    @classmethod
    def never_use_the_local_password_on_a_server(
        cls, value: SecretStr, info: ValidationInfo
    ) -> SecretStr:
        is_local_password = urlsplit(value.get_secret_value()).password == LOCAL_PASSWORD
        if is_local_password and info.data.get("environment") in ON_A_SERVER:
            raise ValueError("has the password from docker-compose.yml, which anyone can read")
        return value

    @field_validator("site_address")
    @classmethod
    def a_public_site_is_locked_or_production(cls, value: str, info: ValidationInfo) -> str:
        """Someone who sets a domain name but forgets the rest gets an error, not a preview."""
        host = value.rpartition("://")[2]
        is_local = host == "" or host.startswith((":", "localhost"))
        if not is_local and info.data.get("environment") not in ON_A_SERVER:
            raise ValueError(
                "is a public address, so GRANTED_ENVIRONMENT must be production or staging"
            )
        return value

    @field_validator("preview_verified")
    @classmethod
    def never_preview_in_production(cls, value: bool, info: ValidationInfo) -> bool:
        # An environment that isn't valid is missing here, so that refuses a preview too.
        if value and info.data.get("environment") in (None, Environment.PRODUCTION):
            raise ValueError("can't be true in production")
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
