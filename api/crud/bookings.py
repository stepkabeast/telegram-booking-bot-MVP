"""Booking CRUD helpers reused by bot + API."""
from __future__ import annotations

from datetime import date, time
from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Booking, BookingStatus, PaymentStatus


async def create_booking(
    session: AsyncSession,
    *,
    user_id: int,
    service_id: int,
    staff_id: Optional[int],
    date_: date,
    start_time: time,
    end_time: time,
    notes: Optional[str] = None,
) -> Optional[Booking]:
    booking = Booking(
        user_id=user_id,
        service_id=service_id,
        staff_id=staff_id,
        date=date_,
        start_time=start_time,
        end_time=end_time,
        status=BookingStatus.pending,
        payment_status=PaymentStatus.unpaid,
        notes=notes,
    )
    session.add(booking)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return None  # slot taken
    await session.refresh(booking)
    return booking


async def list_user_bookings(session: AsyncSession, user_id: int) -> list[Booking]:
    rows = (
        await session.execute(
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.date.desc(), Booking.start_time.desc())
        )
    ).scalars().all()
    return list(rows)
