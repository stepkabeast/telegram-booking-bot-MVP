"""Google Calendar OAuth + sync endpoints (stubs)."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from api.auth.dependencies import get_current_admin
from api.integrations.google_calendar import build_auth_url, sync_confirmed_bookings
from db.models import AdminUser

router = APIRouter()


@router.get("/auth-url")
async def auth_url(_: AdminUser = Depends(get_current_admin)) -> dict[str, str]:
    return {"url": build_auth_url()}


@router.post("/sync")
async def sync(_: AdminUser = Depends(get_current_admin)) -> dict[str, str]:
    count = await sync_confirmed_bookings()
    return {"synced": str(count)}


@router.get("/callback")
async def callback(code: str | None = None) -> dict[str, str]:
    """OAuth2 redirect target. Real implementation exchanges code for tokens
    and stores refresh_token in the Settings table.
    """
    return {"status": "ok", "code_received": bool(code) and "yes" or "no"}
