from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    telegram_bot_token: str
    gemini_api_key: str
    mongodb_uri: str = "mongodb://mongo:27017"
    mongodb_db_name: str = "personal_assistant"


settings = Settings()
