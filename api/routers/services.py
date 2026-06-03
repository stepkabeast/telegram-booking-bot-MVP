from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth.dependencies import get_current_admin
from api.schemas.service import ServiceCreate, ServiceOut, ServiceUpdate
from db.database import get_session
from db.models import AdminUser, Service

router = APIRouter()


@router.get("", response_model=list[ServiceOut])
async def list_services(
    include_inactive: bool = False,
    session: AsyncSession = Depends(get_session),
):
    stmt = select(Service)
    if not include_inactive:
        stmt = stmt.where(Service.is_active.is_(True))
    return (await session.execute(stmt.order_by(Service.id))).scalars().all()


@router.post("", response_model=ServiceOut, status_code=201)
async def create_service(
    payload: ServiceCreate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    svc = Service(**payload.model_dump())
    session.add(svc)
    await session.commit()
    await session.refresh(svc)
    return svc


@router.put("/{service_id}", response_model=ServiceOut)
async def update_service(
    service_id: int,
    payload: ServiceUpdate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    svc = await session.get(Service, service_id)
    if not svc:
        raise HTTPException(404, "Service not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(svc, k, v)
    await session.commit()
    await session.refresh(svc)
    return svc


@router.delete("/{service_id}", status_code=204)
async def delete_service(
    service_id: int,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    svc = await session.get(Service, service_id)
    if not svc:
        raise HTTPException(404, "Service not found")
    svc.is_active = False
    await session.commit()
