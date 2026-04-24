import os
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _parse_database_url(url: str) -> str:
    """Convert Render's postgres:// URL to SQLAlchemy-compatible postgresql+asyncpg://"""
    if url.startswith("postgres://"):
        # Render uses postgres://, but asyncpg needs postgresql+asyncpg://
        return url.replace("postgres://", "postgresql+asyncpg://", 1)
    if url.startswith("postgresql://") and not url.startswith("postgresql+asyncpg://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/fastapi_starter",
        alias="DATABASE_URL",
    )
    database_url_sync: str | None = Field(default=None, alias="DATABASE_URL_SYNC")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")

    # JWT Configuration
    secret_key: str = Field(default="CHANGE_ME_SUPER_SECRET", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=2, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Parse DATABASE_URL to handle Render's format
        if self.database_url:
            self.database_url = _parse_database_url(self.database_url)


settings = Settings()
