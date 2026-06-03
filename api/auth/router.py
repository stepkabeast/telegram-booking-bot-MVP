"""Auth router: login, register first owner, me."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_session
from db.models import AdminRole, AdminUser

from .dependencies import get_current_admin
from .utils import create_access_token, hash_password, verify_password
from api.schemas.auth import AdminCreate, AdminLogin, AdminOut, TokenResponse

router = APIRouter()


@router.post("/register", response_model=AdminOut, status_code=status.HTTP_201_CREATED)
async def register_owner(payload: AdminCreate, session: AsyncSession = Depends(get_session)) -> AdminUser:
    """Create the first owner. Disabled after one admin already exists."""
    count = (await session.execute(select(func.count(AdminUser.id)))).scalar_one()
    if count and count > 0:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Registration is closed")

    admin = AdminUser(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=AdminRole.owner,
    )
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


@router.post("/login", response_model=TokenResponse)
async def login(payload: AdminLogin, session: AsyncSession = Depends(get_session)) -> TokenResponse:
    admin = (
        await session.execute(select(AdminUser).where(AdminUser.email == payload.email))
    ).scalar_one_or_none()
    if not admin or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    token = create_access_token(admin.id, extra={"role": admin.role.value})
    return TokenResponse(access_token=token, role=admin.role.value, email=admin.email)


@router.get("/me", response_model=AdminOut)
async def me(admin: AdminUser = Depends(get_current_admin)) -> AdminUser:
    return admin
