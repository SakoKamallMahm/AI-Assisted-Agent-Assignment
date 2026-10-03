# config.py
from pathlib import Path
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent

env_filename = ".env.production" if os.getenv("APP_ENV") == "production" else ".env.development"
env_path = BASE_DIR / env_filename

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=env_path, env_file_encoding="utf-8")

    environment: str = "development"
    jwt_secret: str
    groq_api_key: str
    database_url: str = "sqlite:///database/data.db"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def cookie_secure(self) -> bool:
        return self.is_production

settings = Settings()  # type: ignore[call-arg]