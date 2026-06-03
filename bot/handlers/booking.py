"""Booking flow handlers (FSM): service → staff → date → time → confirm."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.crud.bookings import create_booking
from api.integrations.click import build_payment_url
from bot.config import get_bot_settings
from bot.handlers.admin_notify import notify_admin
from bot.keyboards.calendar import date_picker_kb
from bot.keyboards.inline import (
    confirm_kb,
    services_kb,
    staff_kb,
    times_kb,
)
from bot.middlewares.i18n import t
from bot.services.slots import get_available_slots, is_day_fully_booked
from bot.states.booking import BookingFlow
from bot.utils.formatting import format_booking_summary
from db.database import AsyncSessionLocal
from db.models import BookingStatus, Service, Staff, User

router = Router(name="booking")


# ---------------- entry ----------------
@router.message(F.text.in_({"📅 Записаться", "📅 Yozilish", "📅 Book"}))
async def start_booking(message: Message, state: FSMContext, lang: str) -> None:
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        services = (
            await session.execute(select(Service).where(Service.is_active.is_(True)).order_by(Service.id))
        ).scalars().all()
    if not services:
        await message.answer("No services configured.")
        return
    kb = services_kb(
        [(s.id, s.name, s.duration_minutes, float(s.price), s.currency.value) for s in services]
    )
    await state.set_state(BookingFlow.choosing_service)
    await message.answer(t(lang, "choose_service"), reply_markup=kb)


# ---------------- step 1: service ----------------
@router.callback_query(F.data.startswith("svc:"), BookingFlow.choosing_service)
async def picked_service(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    service_id = int(cq.data.split(":", 1)[1])
    settings = get_bot_settings()
    await state.update_data(service_id=service_id)

    async with AsyncSessionLocal() as session:  # type: AsyncSession
        if settings.multi_staff:
            staff = (
                await session.execute(select(Staff).where(Staff.is_active.is_(True)).order_by(Staff.id))
            ).scalars().all()
        else:
            staff = []

    if settings.multi_staff and staff:
        kb = staff_kb([(s.id, s.name) for s in staff], t(lang, "any_staff"))
        await state.set_state(BookingFlow.choosing_staff)
        await cq.message.edit_text(t(lang, "choose_staff"), reply_markup=kb)
    else:
        await state.update_data(staff_id=None)
        await state.set_state(BookingFlow.choosing_date)
        await cq.message.edit_text(t(lang, "choose_date"), reply_markup=date_picker_kb())
    await cq.answer()


# ---------------- step 2: staff ----------------
@router.callback_query(F.data.startswith("staff:"), BookingFlow.choosing_staff)
async def picked_staff(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    raw = cq.data.split(":", 1)[1]
    staff_id = None if raw == "none" else int(raw)
    await state.update_data(staff_id=staff_id)

    data = await state.get_data()
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        svc = await session.get(Service, data["service_id"])
        fully_booked: set[date] = set()
        today = date.today()
        for i in range(14):
            d = today + timedelta(days=i)
            if await is_day_fully_booked(
                session, on_date=d, duration_minutes=svc.duration_minutes, staff_id=staff_id
            ):
                fully_booked.add(d)
    await state.set_state(BookingFlow.choosing_date)
    await cq.message.edit_text(t(lang, "choose_date"), reply_markup=date_picker_kb(fully_booked=fully_booked))
    await cq.answer()


# ---------------- step 3: date ----------------
@router.callback_query(F.data.startswith("date:"), BookingFlow.choosing_date)
async def picked_date(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    chosen = date.fromisoformat(cq.data.split(":", 1)[1])
    await state.update_data(date=chosen.isoformat())
    data = await state.get_data()
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        svc = await session.get(Service, data["service_id"])
        slots = await get_available_slots(
            session,
            on_date=chosen,
            duration_minutes=svc.duration_minutes,
            staff_id=data.get("staff_id"),
        )
    if not slots:
        await cq.message.edit_text(t(lang, "no_slots"))
        await state.clear()
        await cq.answer()
        return
    await state.set_state(BookingFlow.choosing_time)
    await cq.message.edit_text(t(lang, "choose_time"), reply_markup=times_kb(slots))
    await cq.answer()


# ---------------- step 4: time ----------------
@router.callback_query(F.data.startswith("time:"), BookingFlow.choosing_time)
async def picked_time(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    hh, mm = cq.data.split(":", 2)[1:]
    slot = time(int(hh), int(mm))
    await state.update_data(start_time=slot.isoformat())

    data = await state.get_data()
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        svc = await session.get(Service, data["service_id"])
        staff_name = None
        if data.get("staff_id"):
            staff = await session.get(Staff, data["staff_id"])
            staff_name = staff.name if staff else None
        price = f"{float(svc.price):.0f} {svc.currency.value}"
        summary = format_booking_summary(
            service_name=svc.name,
            staff_name=staff_name,
            on_date=date.fromisoformat(data["date"]),
            slot=slot,
            price=price,
        )
    text = f"<b>{t(lang, 'confirm_title')}</b>\n\n{summary}"
    await state.set_state(BookingFlow.confirming)
    await cq.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=confirm_kb(t(lang, "confirm_btn"), t(lang, "cancel_btn"), t(lang, "change_btn")),
    )
    await cq.answer()


# ---------------- step 5: confirm ----------------
@router.callback_query(F.data == "confirm:no", BookingFlow.confirming)
async def confirm_no(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await cq.message.edit_text(t(lang, "cancelled"))
    await cq.answer()


@router.callback_query(F.data == "confirm:change", BookingFlow.confirming)
async def confirm_change(cq: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.set_state(BookingFlow.choosing_date)
    await cq.message.edit_text(t(lang, "choose_date"), reply_markup=date_picker_kb())
    await cq.answer()


@router.callback_query(F.data == "confirm:yes", BookingFlow.confirming)
async def confirm_yes(cq: CallbackQuery, state: FSMContext, lang: str, bot: Bot) -> None:
    settings = get_bot_settings()
    data = await state.get_data()
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        user = (
            await session.execute(select(User).where(User.telegram_id == cq.from_user.id))
        ).scalar_one()
        svc = await session.get(Service, data["service_id"])
        on_date = date.fromisoformat(data["date"])
        start = time.fromisoformat(data["start_time"])
        end_dt = datetime.combine(on_date, start) + timedelta(minutes=svc.duration_minutes)
        booking = await create_booking(
            session,
            user_id=user.id,
            service_id=svc.id,
            staff_id=data.get("staff_id"),
            date_=on_date,
            start_time=start,
            end_time=end_dt.time(),
        )

    if booking is None:
        await cq.message.edit_text(t(lang, "slot_taken"))
        await state.clear()
        await cq.answer()
        return

    if settings.payments_enabled:
        url = build_payment_url(booking.id, float(svc.price))
        await cq.message.edit_text(t(lang, "pay_required", url=url))
    else:
        # Auto-confirm if no payment required
        async with AsyncSessionLocal() as session2:  # type: AsyncSession
            b = await session2.get(type(booking), booking.id)
            b.status = BookingStatus.confirmed
            await session2.commit()
        await cq.message.edit_text(
            t(
                lang,
                "confirmed",
                service=svc.name,
                date=on_date.isoformat(),
                time=start.strftime("%H:%M"),
                hours=settings.reminder_hours_before,
            )
        )

    await notify_admin(
        bot,
        f"🆕 New booking #{booking.id}\n"
        f"User: {cq.from_user.full_name} (@{cq.from_user.username or '-'})\n"
        f"Service: {svc.name}\n"
        f"Date: {on_date.isoformat()} {start.strftime('%H:%M')}",
    )
    await state.clear()
    await cq.answer()


@router.callback_query(F.data == "noop")
async def noop(cq: CallbackQuery) -> None:
    await cq.answer()
