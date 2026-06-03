"""Bot entry point. Run with: python -m bot.main"""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import get_bot_settings
from bot.handlers.booking import router as booking_router
from bot.handlers.my_bookings import router as my_bookings_router
from bot.handlers.start import router as start_router
from bot.middlewares.i18n import I18nMiddleware
from bot.services.reminder import setup_reminders

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("bot")


async def main() -> None:
    settings = get_bot_settings()
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN env var is required")

    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    i18n = I18nMiddleware()
    dp.message.middleware(i18n)
    dp.callback_query.middleware(i18n)

    dp.include_router(start_router)
    dp.include_router(booking_router)
    dp.include_router(my_bookings_router)

    scheduler = setup_reminders(bot)
    log.info("Bot started. Reminder scheduler running every 5 minutes.")
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
