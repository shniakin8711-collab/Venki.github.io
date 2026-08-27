from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Angel Beauty CRM"
    database_url: str = "postgresql+psycopg://angel:angel_secret@localhost:5432/angel_beauty"
    secret_key: str = "change-me-in-production-angel-beauty-2026"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    redis_url: str = "redis://localhost:6379/0"
    currency: str = "KZT"
    currency_symbol: str = "₸"
    timezone: str = "Asia/Almaty"
    salon_name: str = "Angel Beauty"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
