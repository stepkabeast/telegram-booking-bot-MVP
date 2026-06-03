"""Available-slot calculation.

Given a date, service duration, and optional staff, returns the list of
available start times based on working hours, existing confirmed/pending
bookings, and a configurable buffer.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Booking, BookingStatus, WorkingHours

BUFFER_MINUTES = 0
SLOT_STEP_MINUTES = 30


def _combine(d: date, t: time) -> datetime:
    return datetime.combine(d, t)


async def _working_hours_for(
    session: AsyncSession, staff_id: Optional[int], dow: int
) -> Optional[WorkingHours]:
    stmt = select(WorkingHours).where(WorkingHours.day_of_week == dow)
    if staff_id is None:
        stmt = stmt.where(WorkingHours.staff_id.is_(None))
    else:
        stmt = stmt.where(WorkingHours.staff_id == staff_id)
    return (await session.execute(stmt)).scalar_one_or_none()


async def get_available_slots(
    session: AsyncSession,
    *,
    on_date: date,
    duration_minutes: int,
    staff_id: Optional[int] = None,
) -> list[time]:
    wh = await _working_hours_for(session, staff_id, on_date.weekday())
    if wh is None:
        # Fallback to default working hours (staff_id None) if a staff is set
        if staff_id is not None:
            wh = await _working_hours_for(session, None, on_date.weekday())
    if wh is None or wh.is_day_off:
        return []

    # Existing bookings that occupy slots
    booking_stmt = (
        select(Booking)
        .where(Booking.date == on_date)
        .where(Booking.status.in_([BookingStatus.pending, BookingStatus.confirmed]))
    )
    if staff_id is not None:
        booking_stmt = booking_stmt.where(Booking.staff_id == staff_id)
    busy = [
        (_combine(on_date, b.start_time), _combine(on_date, b.end_time))
        for b in (await session.execute(booking_stmt)).scalars().all()
    ]

    start_dt = _combine(on_date, wh.start_time)
    end_dt = _combine(on_date, wh.end_time)
    duration = timedelta(minutes=duration_minutes)
    buffer = timedelta(minutes=BUFFER_MINUTES)
    step = timedelta(minutes=SLOT_STEP_MINUTES)

    now = datetime.now()
    cursor = start_dt
    out: list[time] = []
    while cursor + duration <= end_dt:
        if on_date == now.date() and cursor < now:
            cursor += step
            continue
        slot_end = cursor + duration
        clash = False
        for b_start, b_end in busy:
            if not (slot_end + buffer <= b_start or cursor >= b_end + buffer):
                clash = True
                break
        if not clash:
            out.append(cursor.time())
        cursor += step
    return out


async def is_day_fully_booked(
    session: AsyncSession, *, on_date: date, duration_minutes: int, staff_id: Optional[int] = None
) -> bool:
    return not await get_available_slots(
        session, on_date=on_date, duration_minutes=duration_minutes, staff_id=staff_id
    )
