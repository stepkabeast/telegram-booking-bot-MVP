"""Reply keyboards (main menu + phone request)."""
from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove


def phone_request_kb(button_text: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=button_text, request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def main_menu_kb(book_label: str, my_label: str, help_label: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=book_label)],
            [KeyboardButton(text=my_label), KeyboardButton(text=help_label)],
        ],
        resize_keyboard=True,
    )


def hide_kb() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
