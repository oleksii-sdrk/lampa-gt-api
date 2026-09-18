from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_ttl_seconds: int = 900
    refresh_token_ttl_seconds: int = 60 * 60 * 24 * 30
    cookie_secure: bool = False
    csrf_token_ttl_seconds: int = 60 * 60 * 24 * 30

    supabase_url: str
    supabase_publishable_key: str
    supabase_secret_key: str | None = None


@lru_cache
def make_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = Settings()  # type: ignore[call-arg]
