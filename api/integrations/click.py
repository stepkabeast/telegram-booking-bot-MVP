"""Click.uz integration stub.

Click has two webhook stages: ``prepare`` (action=0) and ``complete`` (action=1).
Signature is MD5 of click_trans_id + service_id + secret_key + ... per docs.
"""
from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlencode

from sqlalchemy.ext.asyncio import AsyncSession

from api.config import get_settings
from db.models import Booking, BookingStatus, PaymentStatus

log = logging.getLogger(__name__)


def build_payment_url(booking_id: int, amount_uzs: float) -> str:
    settings = get_settings()
    params = {
        "service_id": settings.click_service_id,
        "merchant_id": settings.click_merchant_id,
        "amount": f"{amount_uzs:.2f}",
        "transaction_param": str(booking_id),
        "return_url": "https://t.me/",  # bot deep-link can be inserted here
    }
    return f"https://my.click.uz/services/pay?{urlencode(params)}"


async def handle_webhook(form: dict[str, Any], session: AsyncSession) -> dict[str, Any]:
    log.info("click webhook: %s", form)
    action = int(form.get("action", 0))
    booking_id = form.get("merchant_trans_id") or form.get("transaction_param")
    error = 0
    error_note = "Success"

    if booking_id is None:
        return {"error": -8, "error_note": "Missing booking id"}

    if action == 0:
        # Prepare: validate booking exists & still bookable
        booking = await session.get(Booking, int(booking_id))
        if not booking:
            return {"error": -5, "error_note": "Booking not found"}
        return {
            "click_trans_id": form.get("click_trans_id"),
            "merchant_trans_id": str(booking_id),
            "merchant_prepare_id": str(booking_id),
            "error": error,
            "error_note": error_note,
        }
    elif action == 1:
        # Complete
        booking = await session.get(Booking, int(booking_id))
        if booking:
            booking.payment_status = PaymentStatus.paid
            booking.status = BookingStatus.confirmed
            booking.payment_id = form.get("click_trans_id")
            await session.commit()
        return {
            "click_trans_id": form.get("click_trans_id"),
            "merchant_trans_id": str(booking_id),
            "merchant_confirm_id": str(booking_id),
            "error": error,
            "error_note": error_note,
        }
    return {"error": -3, "error_note": "Unknown action"}
