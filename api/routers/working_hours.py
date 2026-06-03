from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth.dependencies import get_current_admin
from api.schemas.working_hours import WorkingHoursBulkUpdate, WorkingHoursOut
from db.database import get_session
from db.models import AdminUser, WorkingHours

router = APIRouter()


@router.get("", response_model=list[WorkingHoursOut])
async def list_working_hours(
    staff_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    stmt = select(WorkingHours)
    if staff_id is not None:
        stmt = stmt.where(WorkingHours.staff_id == staff_id)
    else:
        stmt = stmt.where(WorkingHours.staff_id.is_(None))
    return (await session.execute(stmt.order_by(WorkingHours.day_of_week))).scalars().all()


@router.put("", response_model=list[WorkingHoursOut])
async def bulk_update_working_hours(
    payload: WorkingHoursBulkUpdate,
    session: AsyncSession = Depends(get_session),
    _: AdminUser = Depends(get_current_admin),
):
    # Group by staff_id to support partial updates per staff scope.
    staff_ids = {item.staff_id for item in payload.items}
    for sid in staff_ids:
        await session.execute(delete(WorkingHours).where(WorkingHours.staff_id.is_(sid) if sid is None else WorkingHours.staff_id == sid))
    for item in payload.items:
        session.add(WorkingHours(**item.model_dump()))
    await session.commit()

    # Return everything we just wrote
    result_rows: list[WorkingHours] = []
    for sid in staff_ids:
        stmt = select(WorkingHours).where(WorkingHours.staff_id.is_(sid) if sid is None else WorkingHours.staff_id == sid)
        result_rows.extend((await session.execute(stmt)).scalars().all())
    return result_rows
