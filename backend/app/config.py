from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/vaccine_booking"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60
    frontend_url: str = "http://localhost:5173"
    jwt_algorithm: str = "HS256"
    api_prefix: str = "/api"
    app_name: str = "Hospital Vaccine Booking API"
    debug: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
