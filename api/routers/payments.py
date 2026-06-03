"""Payment webhook stubs for Payme & Click.

Real Merchant API handlers verify signature, implement CheckPerformTransaction /
CreateTransaction / PerformTransaction / CancelTransaction / CheckTransaction
for Payme and prepare/complete for Click. These stubs mark the booking as paid
when called and are intended as a starting point.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from api.integrations import click as click_integration
from api.integrations import payme as payme_integration
from db.database import get_session

router = APIRouter()


@router.post("/payme/webhook")
async def payme_webhook(request: Request, session: AsyncSession = Depends(get_session)) -> dict[str, Any]:
    payload = await request.json()
    return await payme_integration.handle_webhook(payload, session)


@router.post("/click/webhook")
async def click_webhook(request: Request, session: AsyncSession = Depends(get_session)) -> dict[str, Any]:
    form = dict(await request.form())
    return await click_integration.handle_webhook(form, session)
