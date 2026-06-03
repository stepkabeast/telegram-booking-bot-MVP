"""Lightweight dict-based i18n middleware.

Adds ``i18n`` and ``lang`` keys into the handler context based on the user's
saved language preference (default "ru"). Use ``i18n("key")`` to translate.
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import AsyncSessionLocal
from db.models import User

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "ru": {
        "welcome": "Здравствуйте! Я бот для записи в {business}.\nВыберите язык:",
        "ask_phone": "Поделитесь номером телефона, чтобы продолжить.",
        "share_phone_btn": "📱 Поделиться номером",
        "thanks_registered": "Спасибо, {name}! Чем могу помочь?",
        "menu_book": "📅 Записаться",
        "menu_my": "🗂 Мои записи",
        "menu_help": "ℹ️ Помощь",
        "choose_service": "Выберите услугу:",
        "choose_staff": "Выберите специалиста:",
        "any_staff": "Любой свободный",
        "choose_date": "Выберите дату:",
        "choose_time": "Выберите время:",
        "no_slots": "На эту дату нет свободных слотов.",
        "confirm_title": "Подтвердите запись:",
        "confirm_btn": "✅ Подтвердить",
        "cancel_btn": "❌ Отменить",
        "change_btn": "✏️ Изменить",
        "confirmed": "Запись подтверждена! {service} — {date} в {time}.\nНапомню за {hours} ч.",
        "cancelled": "Запись отменена.",
        "my_empty": "У вас пока нет записей.",
        "back": "← Назад",
        "reminder": "Напоминание: у вас {service} {date} в {time}.",
        "slot_taken": "Этот слот только что заняли. Попробуйте другой.",
        "pay_required": "Для подтверждения оплатите по ссылке: {url}",
    },
    "uz": {
        "welcome": "Salom! Men {business} uchun yozilish botiman.\nTilni tanlang:",
        "ask_phone": "Davom etish uchun telefon raqamingizni yuboring.",
        "share_phone_btn": "📱 Raqamni ulashish",
        "thanks_registered": "Rahmat, {name}! Sizga qanday yordam beray?",
        "menu_book": "📅 Yozilish",
        "menu_my": "🗂 Yozuvlarim",
        "menu_help": "ℹ️ Yordam",
        "choose_service": "Xizmatni tanlang:",
        "choose_staff": "Mutaxassisni tanlang:",
        "any_staff": "Istalgan bo'sh",
        "choose_date": "Sanani tanlang:",
        "choose_time": "Vaqtni tanlang:",
        "no_slots": "Bu sanaga bo'sh vaqt yo'q.",
        "confirm_title": "Yozuvni tasdiqlang:",
        "confirm_btn": "✅ Tasdiqlash",
        "cancel_btn": "❌ Bekor qilish",
        "change_btn": "✏️ O'zgartirish",
        "confirmed": "Yozuv tasdiqlandi! {service} — {date} {time}.\n{hours} soat oldin eslataman.",
        "cancelled": "Yozuv bekor qilindi.",
        "my_empty": "Sizda hali yozuvlar yo'q.",
        "back": "← Orqaga",
        "reminder": "Eslatma: {service} {date} {time}.",
        "slot_taken": "Bu vaqt endigina band qilindi. Boshqasini tanlang.",
        "pay_required": "Tasdiqlash uchun to'lang: {url}",
    },
    "en": {
        "welcome": "Hi! I'm a booking assistant for {business}.\nChoose a language:",
        "ask_phone": "Please share your phone number to continue.",
        "share_phone_btn": "📱 Share phone",
        "thanks_registered": "Thanks, {name}! How can I help?",
        "menu_book": "📅 Book",
        "menu_my": "🗂 My bookings",
        "menu_help": "ℹ️ Help",
        "choose_service": "Choose a service:",
        "choose_staff": "Choose a specialist:",
        "any_staff": "Any available",
        "choose_date": "Choose a date:",
        "choose_time": "Choose a time:",
        "no_slots": "No available slots on this date.",
        "confirm_title": "Confirm your booking:",
        "confirm_btn": "✅ Confirm",
        "cancel_btn": "❌ Cancel",
        "change_btn": "✏️ Change",
        "confirmed": "Booking confirmed! {service} on {date} at {time}.\nI'll remind you {hours}h before.",
        "cancelled": "Booking cancelled.",
        "my_empty": "You have no bookings yet.",
        "back": "← Back",
        "reminder": "Reminder: you have {service} on {date} at {time}.",
        "slot_taken": "This slot was just taken. Please choose another one.",
        "pay_required": "Please pay to confirm: {url}",
    },
}


def t(lang: str, key: str, **fmt: Any) -> str:
    table = TRANSLATIONS.get(lang) or TRANSLATIONS["ru"]
    text = table.get(key) or TRANSLATIONS["ru"].get(key) or key
    if fmt:
        try:
            return text.format(**fmt)
        except Exception:
            return text
    return text


class I18nMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        tg_user: TgUser | None = data.get("event_from_user")
        lang = "ru"
        if tg_user is not None:
            async with AsyncSessionLocal() as session:  # type: AsyncSession
                u = (
                    await session.execute(
                        select(User).where(User.telegram_id == tg_user.id)
                    )
                ).scalar_one_or_none()
                if u:
                    lang = u.language.value
        data["lang"] = lang
        data["i18n"] = lambda key, **fmt: t(lang, key, **fmt)
        return await handler(event, data)
