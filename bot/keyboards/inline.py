"""Inline keyboards for booking flow."""
from __future__ import annotations

from datetime import time
from typing import Iterable

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def language_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def services_kb(services: Iterable[tuple[int, str, int, float, str]]) -> InlineKeyboardMarkup:
    """services: iterable of (id, name, duration_minutes, price, currency)."""
    rows = []
    for sid, name, duration, price, currency in services:
        label = f"{name} • {duration}m • {price:.0f} {currency}"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"svc:{sid}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def staff_kb(items: Iterable[tuple[int | None, str]], any_label: str) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=any_label, callback_data="staff:none")]]
    for sid, name in items:
        rows.append([InlineKeyboardButton(text=name, callback_data=f"staff:{sid}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def times_kb(slots: Iterable[time]) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(text=t.strftime("%H:%M"), callback_data=f"time:{t.strftime('%H:%M')}")
        for t in slots
    ]
    rows = [buttons[i : i + 3] for i in range(0, len(buttons), 3)]
    return InlineKeyboardMarkup(inline_keyboard=rows or [[InlineKeyboardButton(text="—", callback_data="noop")]])


def confirm_kb(confirm_label: str, cancel_label: str, change_label: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=confirm_label, callback_data="confirm:yes")],
            [
                InlineKeyboardButton(text=change_label, callback_data="confirm:change"),
                InlineKeyboardButton(text=cancel_label, callback_data="confirm:no"),
            ],
        ]
    )


def my_bookings_kb(items: Iterable[tuple[int, str]]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=label, callback_data=f"my:{bid}")] for bid, label in items
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows or [[InlineKeyboardButton(text="—", callback_data="noop")]])


def booking_detail_kb(booking_id: int, cancel_label: str, back_label: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=cancel_label, callback_data=f"cancel_booking:{booking_id}")],
            [InlineKeyboardButton(text=back_label, callback_data="my:back")],
        ]
    )
