from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.auth.dependencies import get_current_admin
from api.schemas.booking import (
    BookingDetail,
    BookingOut,
    BookingStats,
    BookingStatusUpdate,
)
from db.database import get_session
from db.models import (
    AdminUser,
    Booking,
    BookingStatus,
    Service,
    Staff,
    User,
)

router = APIRouter()


def _to_detail(b: Booking) -> BookingDetail:
    return BookingDetail(
        id=b.id,
        user_id=b.user_id,
        service_id=b.service_id,
        staff_id=b.staff_id,
        date=b.date,
        start_time=b.start_time,
        end_time=b.end_time,
        status=b.status.value,
        payment_status=b.payment_status.value,
        payment_id=b.payment_id,
        reminder_sent=b.reminder_sent,
        notes=b.notes,
        created_at=b.created_at,
        user_full_name=b.user.full_name if b.user else None,
        user_phone=b.user.phone if b.user else None,
        user_telegram_username=b.user.username if b.user else None,
        service_name=b.service.name if b.service else None,
        staff_name=b.staff.name if b.staff else None,
    )


@router.get("", response_model=list[BookingDetail])
async def list_bookings(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    status: Optional[str] = None,
    staff_id: Optional[int] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    stmt = (
        select(Booking)
        .options(
            selectinload(Booking.user),
            selectinload(Booking.service),
            selectinload(Booking.staff),
        )
        .order_by(desc(Booking.date), desc(Booking.start_time))
    )
    if date_from:
        stmt = stmt.where(Booking.date >= date_from)
    if date_to:
        stmt = stmt.where(Booking.date <= date_to)
    if status:
        stmt = stmt.where(Booking.status == BookingStatus(status))
    if staff_id is not None:
        stmt = stmt.where(Booking.staff_id == staff_id)
    stmt = stmt.limit(limit).offset(offset)
    rows = (await session.execute(stmt)).scalars().all()
    return [_to_detail(b) for b in rows]


@router.get("/stats", response_model=BookingStats)
async def booking_stats(
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    today = date.today()
    month_start = today - timedelta(days=30)

    total = (await session.execute(select(func.count(Booking.id)))).scalar_one()
    confirmed = (
        await session.execute(
            select(func.count(Booking.id)).where(Booking.status == BookingStatus.confirmed)
        )
    ).scalar_one()
    cancelled = (
        await session.execute(
            select(func.count(Booking.id)).where(Booking.status == BookingStatus.cancelled)
        )
    ).scalar_one()

    revenue_row = (
        await session.execute(
            select(func.coalesce(func.sum(Service.price), 0))
            .select_from(Booking)
            .join(Service, Booking.service_id == Service.id)
            .where(Booking.status.in_([BookingStatus.confirmed, BookingStatus.completed]))
        )
    ).scalar_one()
    revenue = float(revenue_row or Decimal("0"))

    cancellation_rate = (cancelled / total * 100.0) if total else 0.0

    popular_rows = (
        await session.execute(
            select(Service.name, func.count(Booking.id).label("c"))
            .join(Booking, Booking.service_id == Service.id)
            .group_by(Service.name)
            .order_by(desc("c"))
            .limit(5)
        )
    ).all()
    popular_services = [{"name": r[0], "count": int(r[1])} for r in popular_rows]

    per_day_rows = (
        await session.execute(
            select(Booking.date, func.count(Booking.id).label("c"))
            .where(Booking.date >= month_start)
            .group_by(Booking.date)
            .order_by(Booking.date)
        )
    ).all()
    bookings_per_day = [{"date": r[0].isoformat(), "count": int(r[1])} for r in per_day_rows]

    return BookingStats(
        total_bookings=int(total or 0),
        confirmed_bookings=int(confirmed or 0),
        cancelled_bookings=int(cancelled or 0),
        revenue=revenue,
        cancellation_rate=cancellation_rate,
        popular_services=popular_services,
        bookings_per_day=bookings_per_day,
    )


@router.get("/{booking_id}", response_model=BookingDetail)
async def get_booking(
    booking_id: int,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    b = (
        await session.execute(
            select(Booking)
            .options(
                selectinload(Booking.user),
                selectinload(Booking.service),
                selectinload(Booking.staff),
            )
            .where(Booking.id == booking_id)
        )
    ).scalar_one_or_none()
    if not b:
        raise HTTPException(404, "Booking not found")
    return _to_detail(b)


@router.put("/{booking_id}/status", response_model=BookingDetail)
async def update_status(
    booking_id: int,
    payload: BookingStatusUpdate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    b = (
        await session.execute(
            select(Booking)
            .options(
                selectinload(Booking.user),
                selectinload(Booking.service),
                selectinload(Booking.staff),
            )
            .where(Booking.id == booking_id)
        )
    ).scalar_one_or_none()
    if not b:
        raise HTTPException(404, "Booking not found")
    try:
        b.status = BookingStatus(payload.status)
    except ValueError:
        raise HTTPException(400, f"Invalid status: {payload.status}")
    await session.commit()
    await session.refresh(b)
    return _to_detail(b)
