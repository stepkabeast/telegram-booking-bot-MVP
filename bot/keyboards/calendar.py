"""Simple 14-day inline calendar picker."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Set

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def date_picker_kb(start: date | None = None, days: int = 14, fully_booked: Set[date] | None = None) -> InlineKeyboardMarkup:
    fully_booked = fully_booked or set()
    start = start or date.today()
    rows: list[list[InlineKeyboardButton]] = []
    row: list[InlineKeyboardButton] = []
    for i in range(days):
        d = start + timedelta(days=i)
        is_booked = d in fully_booked
        label = ("🚫 " if is_booked else "") + f"{d.day:02d}.{d.month:02d} ({WEEKDAYS[d.weekday()]})"
        cb = "noop" if is_booked else f"date:{d.isoformat()}"
        row.append(InlineKeyboardButton(text=label, callback_data=cb))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)
