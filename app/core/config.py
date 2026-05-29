from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    enable_scheduler: bool = False
    scheduler_interval_days: int = 3
    llm_provider: str = "mock"
    openai_api_key: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    admin_chat_ids: str = ""
    log_level: str = "INFO"
    responsible_lead: str = "Team Lead"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def allowed_chat_ids(self) -> set[int]:
        values = []
        if self.telegram_chat_id:
            values.append(self.telegram_chat_id)
        if self.admin_chat_ids:
            values.extend(self.admin_chat_ids.split(","))
        result: set[int] = set()
        for value in values:
            value = value.strip()
            if value.isdigit():
                result.add(int(value))
        return result


@lru_cache
def get_settings() -> Settings:
    return Settings()
