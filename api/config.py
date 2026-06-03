"""API configuration loaded from environment variables."""
from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel


class Settings(BaseModel):
    # JWT
    jwt_secret: str = os.getenv("JWT_SECRET", "change-me-in-prod")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

    # App
    business_name: str = os.getenv("BUSINESS_NAME", "My Salon")
    timezone: str = os.getenv("TIMEZONE", "Asia/Tashkent")
    reminder_hours_before: int = int(os.getenv("REMINDER_HOURS_BEFORE", "2"))

    # Telegram
    bot_token: str = os.getenv("BOT_TOKEN", "")
    admin_telegram_id: int = int(os.getenv("ADMIN_TELEGRAM_ID", "0") or "0")

    # Payme
    payme_merchant_id: str = os.getenv("PAYME_MERCHANT_ID", "")
    payme_secret_key: str = os.getenv("PAYME_SECRET_KEY", "")

    # Click
    click_service_id: str = os.getenv("CLICK_SERVICE_ID", "")
    click_merchant_id: str = os.getenv("CLICK_MERCHANT_ID", "")
    click_secret_key: str = os.getenv("CLICK_SECRET_KEY", "")

    # Google
    google_client_id: str = os.getenv("GOOGLE_CLIENT_ID", "")
    google_client_secret: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    google_redirect_uri: str = os.getenv(
        "GOOGLE_REDIRECT_URI", "http://localhost:8000/api/calendar/callback"
    )

    # CORS
    cors_origins: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")


@lru_cache
def get_settings() -> Settings:
    return Settings()
