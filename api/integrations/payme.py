"""Payme (Paycom) integration stub.

Real Merchant API methods to implement (JSON-RPC over HTTP Basic auth):
- CheckPerformTransaction
- CreateTransaction
- PerformTransaction
- CancelTransaction
- CheckTransaction
- GetStatement

For now we build a checkout URL and accept a simple webhook to mark bookings paid.
"""
from __future__ import annotations

import base64
import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from api.config import get_settings
from db.models import Booking, BookingStatus, PaymentStatus

log = logging.getLogger(__name__)


def build_checkout_url(booking_id: int, amount_uzs: float) -> str:
    settings = get_settings()
    amount_tiyin = int(round(amount_uzs * 100))
    params = (
        f"m={settings.payme_merchant_id};"
        f"ac.booking_id={booking_id};"
        f"a={amount_tiyin}"
    )
    encoded = base64.b64encode(params.encode("utf-8")).decode("utf-8")
    return f"https://checkout.paycom.uz/{encoded}"


async def handle_webhook(payload: dict[str, Any], session: AsyncSession) -> dict[str, Any]:
    """Stub webhook handler. A production implementation must verify Basic
    auth header against PAYME_SECRET_KEY and route by JSON-RPC ``method``.
    """
    log.info("payme webhook: %s", payload)
    method = payload.get("method")
    params = payload.get("params", {})
    account = params.get("account", {})
    booking_id = account.get("booking_id")

    if method == "PerformTransaction" and booking_id:
        booking = await session.get(Booking, int(booking_id))
        if booking:
            booking.payment_status = PaymentStatus.paid
            booking.status = BookingStatus.confirmed
            booking.payment_id = params.get("id")
            await session.commit()
    return {"result": {"state": 2}}
