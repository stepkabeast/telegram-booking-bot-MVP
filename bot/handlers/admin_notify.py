"""Send notifications to the configured admin Telegram ID."""
from __future__ import annotations

import logging

from aiogram import Bot

from bot.config import get_bot_settings

log = logging.getLogger(__name__)


async def notify_admin(bot: Bot, text: str) -> None:
    settings = get_bot_settings()
    if not settings.admin_telegram_id:
        return
    try:
        await bot.send_message(settings.admin_telegram_id, text, parse_mode="HTML")
    except Exception as e:  # noqa: BLE001
        log.warning("admin notify failed: %s", e)
