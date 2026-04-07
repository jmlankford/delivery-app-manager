from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://delivery_user:changeme@db:5432/delivery_app"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # Square
    square_access_token: str = ""
    square_webhook_signature_key: str = ""
    square_location_id: str = ""
    square_environment: str = "production"

    # DoorDash
    doordash_developer_id: str = ""
    doordash_key_id: str = ""
    doordash_signing_secret: str = ""
    doordash_business_id: str = ""
    doordash_store_id: str = ""

    # Grubhub
    grubhub_client_id: str = ""
    grubhub_client_secret: str = ""
    grubhub_restaurant_id: str = ""

    # Uber Eats
    ubereats_client_id: str = ""
    ubereats_client_secret: str = ""
    ubereats_store_id: str = ""

    # Email
    email_backend: str = "smtp"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    sendgrid_api_key: str = ""
    alert_email_to: str = ""

    # App
    secret_key: str = "change-this-to-a-long-random-string"
    allowed_origins: str = "http://localhost:5173"
    media_root: str = "/var/app/media"
    media_url: str = "http://localhost:8000/media"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
