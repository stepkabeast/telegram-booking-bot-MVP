"""Message formatters."""
from __future__ import annotations

from datetime import date, time


def format_booking_summary(*, service_name: str, staff_name: str | None, on_date: date, slot: time, price: str) -> str:
    lines = [
        f"<b>Service:</b> {service_name}",
    ]
    if staff_name:
        lines.append(f"<b>Staff:</b> {staff_name}")
    lines.append(f"<b>Date:</b> {on_date.isoformat()}")
    lines.append(f"<b>Time:</b> {slot.strftime('%H:%M')}")
    lines.append(f"<b>Price:</b> {price}")
    return "\n".join(lines)
