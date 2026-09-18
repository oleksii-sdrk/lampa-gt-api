from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    cookie_secure: bool = False
    csrf_token_ttl_seconds: int = 60 * 60 * 24 * 30

    supabase_url: str
    supabase_publishable_key: str
    supabase_secret_key: str | None = None

    # Comma-separated list, e.g. "http://localhost:3000,https://app.example.com"
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def make_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = Settings()  # type: ignore[call-arg]
