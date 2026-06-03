"""Bot configuration loaded from environment variables."""
from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel


class BotSettings(BaseModel):
    bot_token: str = os.getenv("BOT_TOKEN", "")
    admin_telegram_id: int = int(os.getenv("ADMIN_TELEGRAM_ID", "0") or "0")
    business_name: str = os.getenv("BUSINESS_NAME", "My Salon")
    timezone: str = os.getenv("TIMEZONE", "Asia/Tashkent")
    reminder_hours_before: int = int(os.getenv("REMINDER_HOURS_BEFORE", "2"))
    payments_enabled: bool = os.getenv("PAYMENTS_ENABLED", "0") == "1"
    multi_staff: bool = os.getenv("MULTI_STAFF", "1") == "1"


@lru_cache
def get_bot_settings() -> BotSettings:
    return BotSettings()
