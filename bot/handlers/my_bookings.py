"""View and cancel upcoming bookings."""
from __future__ import annotations

from datetime import date

from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from bot.handlers.admin_notify import notify_admin
from bot.keyboards.inline import booking_detail_kb, my_bookings_kb
from bot.middlewares.i18n import t
from db.database import AsyncSessionLocal
from db.models import Booking, BookingStatus, User

router = Router(name="my_bookings")


async def _list_for(user_tg_id: int) -> tuple[list[Booking], User | None]:
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        user = (
            await session.execute(select(User).where(User.telegram_id == user_tg_id))
        ).scalar_one_or_none()
        if not user:
            return [], None
        rows = (
            await session.execute(
                select(Booking)
                .options(selectinload(Booking.service))
                .where(
                    Booking.user_id == user.id,
                    Booking.date >= date.today(),
                    Booking.status.in_([BookingStatus.pending, BookingStatus.confirmed]),
                )
                .order_by(Booking.date, Booking.start_time)
            )
        ).scalars().all()
        return list(rows), user


@router.message(F.text.in_({"🗂 Мои записи", "🗂 Yozuvlarim", "🗂 My bookings"}))
async def list_my(message: Message, lang: str) -> None:
    rows, _ = await _list_for(message.from_user.id)
    if not rows:
        await message.answer(t(lang, "my_empty"))
        return
    items = [
        (b.id, f"{b.date.isoformat()} {b.start_time.strftime('%H:%M')} — {b.service.name}")
        for b in rows
    ]
    await message.answer(t(lang, "menu_my"), reply_markup=my_bookings_kb(items))


@router.callback_query(F.data.startswith("my:"))
async def detail(cq: CallbackQuery, lang: str) -> None:
    payload = cq.data.split(":", 1)[1]
    if payload == "back":
        rows, _ = await _list_for(cq.from_user.id)
        items = [
            (b.id, f"{b.date.isoformat()} {b.start_time.strftime('%H:%M')} — {b.service.name}")
            for b in rows
        ]
        await cq.message.edit_text(t(lang, "menu_my"), reply_markup=my_bookings_kb(items))
        await cq.answer()
        return

    booking_id = int(payload)
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        b = (
            await session.execute(
                select(Booking)
                .options(selectinload(Booking.service), selectinload(Booking.staff))
                .where(Booking.id == booking_id)
            )
        ).scalar_one_or_none()
    if not b:
        await cq.answer("Not found", show_alert=True)
        return
    text = (
        f"<b>{b.service.name}</b>\n"
        f"📅 {b.date.isoformat()} {b.start_time.strftime('%H:%M')}–{b.end_time.strftime('%H:%M')}\n"
        f"Status: {b.status.value}\n"
        f"Payment: {b.payment_status.value}"
    )
    await cq.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=booking_detail_kb(b.id, t(lang, "cancel_btn"), t(lang, "back")),
    )
    await cq.answer()


@router.callback_query(F.data.startswith("cancel_booking:"))
async def cancel_booking(cq: CallbackQuery, lang: str, bot: Bot) -> None:
    booking_id = int(cq.data.split(":", 1)[1])
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        b = await session.get(Booking, booking_id)
        if not b:
            await cq.answer("Not found", show_alert=True)
            return
        b.status = BookingStatus.cancelled
        await session.commit()
    await cq.message.edit_text(t(lang, "cancelled"))
    await notify_admin(bot, f"❌ Booking #{booking_id} cancelled by user @{cq.from_user.username or '-'}")
    await cq.answer()
