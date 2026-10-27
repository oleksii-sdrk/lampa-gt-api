from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    root_path: str = "/api"

    cron_secret: str

    database_url: str

    supabase_url: str
    # Only needed for POST /dev/tokens (see app/core/routers/dev.py) --
    # never required in production, where that router isn't mounted.
    supabase_publishable_key: str | None = None
    # Writes to the project's storage buckets (scripts/, image uploads).
    supabase_secret_key: str | None = None

    # Gates dev-only tooling (e.g. POST /dev/tokens). Must stay False
    # unless explicitly set in a local .env -- never set in production.
    debug: bool = False

    # Comma-separated list, e.g. "http://localhost:3000,https://app.example.com"
    cors_origins: str = "http://localhost:3000"
    cors_origin_regex: str | None = None

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def make_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = Settings()  # type: ignore[call-arg]
