"""APScheduler reminder setup."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import get_bot_settings
from bot.middlewares.i18n import t
from db.database import AsyncSessionLocal
from db.models import Booking, BookingStatus

log = logging.getLogger(__name__)


async def _send_due_reminders(bot: Bot) -> None:
    settings = get_bot_settings()
    threshold = datetime.now() + timedelta(hours=settings.reminder_hours_before)
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        rows = (
            await session.execute(
                select(Booking).where(
                    Booking.status == BookingStatus.confirmed,
                    Booking.reminder_sent.is_(False),
                )
            )
        ).scalars().all()

        for b in rows:
            slot_dt = datetime.combine(b.date, b.start_time)
            if slot_dt <= threshold and slot_dt > datetime.now():
                await session.refresh(b, attribute_names=["user", "service"])
                lang = b.user.language.value if b.user else "ru"
                text = t(
                    lang,
                    "reminder",
                    service=b.service.name if b.service else "",
                    date=b.date.isoformat(),
                    time=b.start_time.strftime("%H:%M"),
                )
                try:
                    await bot.send_message(b.user.telegram_id, text)
                    b.reminder_sent = True
                except Exception as e:  # noqa: BLE001
                    log.warning("reminder send failed for booking %s: %s", b.id, e)
        await session.commit()


def setup_reminders(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(_send_due_reminders, "interval", minutes=5, args=[bot], id="reminders")
    scheduler.start()
    return scheduler
