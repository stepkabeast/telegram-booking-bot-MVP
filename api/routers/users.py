from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.auth.dependencies import get_current_admin
from api.schemas.user import UserOut
from db.database import get_session
from db.models import AdminUser, Booking, User

router = APIRouter()


@router.get("", response_model=list[UserOut])
async def list_users(
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    rows = (
        await session.execute(
            select(
                User,
                func.count(Booking.id).label("bookings_count"),
                func.max(Booking.created_at).label("last_visit"),
            )
            .outerjoin(Booking, Booking.user_id == User.id)
            .group_by(User.id)
            .order_by(desc("last_visit"))
        )
    ).all()
    return [
        UserOut(
            id=u.id,
            telegram_id=u.telegram_id,
            full_name=u.full_name,
            phone=u.phone,
            username=u.username,
            language=u.language.value,
            created_at=u.created_at,
            bookings_count=int(count or 0),
            last_visit=last_visit,
        )
        for u, count, last_visit in rows
    ]


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    u = (
        await session.execute(
            select(User).options(selectinload(User.bookings)).where(User.id == user_id)
        )
    ).scalar_one_or_none()
    if not u:
        raise HTTPException(404, "User not found")
    return UserOut(
        id=u.id,
        telegram_id=u.telegram_id,
        full_name=u.full_name,
        phone=u.phone,
        username=u.username,
        language=u.language.value,
        created_at=u.created_at,
        bookings_count=len(u.bookings),
        last_visit=max((b.created_at for b in u.bookings), default=None),
    )
