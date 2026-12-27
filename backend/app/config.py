from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AliasChoices, Field


class Settings(BaseSettings):
    gemini_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GEMINI_API_KEY", "PRGUARD_GEMINI_API_KEY"),
    )
    github_token: str = Field(
        default="",
        validation_alias=AliasChoices("GITHUB_TOKEN", "PRGUARD_GITHUB_TOKEN"),
    )
    github_webhook_secret: str = Field(
        default="",
        validation_alias=AliasChoices("GITHUB_WEBHOOK_SECRET", "PRGUARD_WEBHOOK_SECRET"),
    )
    github_api_version: str = "2026-03-10"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()