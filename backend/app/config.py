from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./weather.db"
    REDIS_URL: Optional[str] = None
    SECRET_KEY: str = "your-secret-key-change-in-production-please-use-a-long-random-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    WEATHER_API_KEY: Optional[str] = None
    WEATHER_API_BASE_URL: str = "https://api.openweathermap.org/data/2.5"

    class Config:
        env_file = ".env"
        case_sensitive = True
        env_file_encoding = "utf-8"

    @property
    def use_redis(self) -> bool:
        return self.REDIS_URL is not None and self.REDIS_URL.strip() != ""


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
