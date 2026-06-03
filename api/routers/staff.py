from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth.dependencies import get_current_admin
from api.schemas.staff import StaffCreate, StaffOut, StaffUpdate
from db.database import get_session
from db.models import AdminUser, Staff

router = APIRouter()


@router.get("", response_model=list[StaffOut])
async def list_staff(
    include_inactive: bool = False,
    session: AsyncSession = Depends(get_session),
):
    stmt = select(Staff)
    if not include_inactive:
        stmt = stmt.where(Staff.is_active.is_(True))
    return (await session.execute(stmt.order_by(Staff.id))).scalars().all()


@router.post("", response_model=StaffOut, status_code=201)
async def create_staff(
    payload: StaffCreate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    s = Staff(**payload.model_dump())
    session.add(s)
    await session.commit()
    await session.refresh(s)
    return s


@router.put("/{staff_id}", response_model=StaffOut)
async def update_staff(
    staff_id: int,
    payload: StaffUpdate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    s = await session.get(Staff, staff_id)
    if not s:
        raise HTTPException(404, "Staff not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    await session.commit()
    await session.refresh(s)
    return s


@router.delete("/{staff_id}", status_code=204)
async def delete_staff(
    staff_id: int,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    s = await session.get(Staff, staff_id)
    if not s:
        raise HTTPException(404, "Staff not found")
    s.is_active = False
    await session.commit()
