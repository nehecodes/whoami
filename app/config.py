from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from pathlib import Path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )
    agify_url: str
    genderize_url: str
    nationalize_url: str
    db_host: str
    db_name: str
    db_port: int
    db_secret: SecretStr


settings = Settings()
