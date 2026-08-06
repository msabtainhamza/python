from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    PORT: int = 8001

    HANRON_API_URL: str

    DB_PORT: int
    DB_HOST: str
    DB_USER: str
    DB_NAME: str
    DB_PASS: str

    API_SECRET: str = "test"
    ENABLE_AUTH: bool = False
    REQUEST_LIMIT: int = 100
    WINDOW_SECONDS: int = 60

    class Config:
        env_file = BASE_DIR / ".env"
        env_file_encoding = "utf-8"

settings = Settings()