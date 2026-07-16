import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # SMTP
    SMTP_HOST: str = Field(..., alias="SMTP_HOST")
    SMTP_PORT: int = Field(587, alias="SMTP_PORT")
    SMTP_USER: str = Field(..., alias="SMTP_USER")
    SMTP_PASSWORD: str = Field(..., alias="SMTP_PASSWORD")
    OWNER_EMAIL: str = Field(..., alias="OWNER_EMAIL")

    # OpenAI
    OPENAI_API_KEY: str = Field(..., alias="OPENAI_API_KEY")

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(5, alias="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_PERIOD: int = Field(60, alias="RATE_LIMIT_PERIOD")  # seconds

    # File paths
    LOG_FILE: str = Field("logs/app.log", alias="LOG_FILE")
    STATS_FILE: str = Field("data/stats.json", alias="STATS_FILE")
    RATE_LIMIT_FILE: str = Field("data/rate_limit.json", alias="RATE_LIMIT_FILE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # игнорируем лишние переменные

    def ensure_directories(self) -> None:
        """Создаёт все необходимые директории для файлов."""
        for file_path in [self.LOG_FILE, self.STATS_FILE, self.RATE_LIMIT_FILE]:
            dir_path = Path(file_path).parent
            if not dir_path.exists():
                dir_path.mkdir(parents=True, exist_ok=True)

# Создаём глобальный объект настроек (синглтон)
settings = Settings()
settings.ensure_directories()