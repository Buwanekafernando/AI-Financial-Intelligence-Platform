from functools import lru_cache

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    database_url: SecretStr

    @field_validator("database_url")
    @classmethod
    def check_url(cls, value: SecretStr):
        if not value.get_secret_value().startswith("postgresql+psycopg://"):
            raise ValueError("Use a PostgreSQL psycopg URL")
        return value


class Settings(DatabaseSettings):
    jwt_secret: SecretStr
    issuer: str = "financial-intelligence-api"
    audience: str = "financial-intelligence-client"

    @field_validator("jwt_secret")
    @classmethod
    def check_key(cls, value: SecretStr):
        if len(value.get_secret_value().strip().encode()) < 32:
            raise ValueError("Generate a random signing key of at least 32 bytes")
        return value


@lru_cache
def settings() -> Settings:
    return Settings()
