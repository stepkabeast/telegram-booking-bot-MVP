"""/start onboarding: language → phone → main menu."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import get_bot_settings
from bot.keyboards.inline import language_kb
from bot.keyboards.reply import main_menu_kb, phone_request_kb
from bot.middlewares.i18n import t
from bot.states.booking import Onboarding
from db.database import AsyncSessionLocal
from db.models import Language, User

router = Router(name="start")


def _menu(i18n) -> object:
    return main_menu_kb(i18n("menu_book"), i18n("menu_my"), i18n("menu_help"))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, i18n) -> None:
    settings = get_bot_settings()
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        user = (
            await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        ).scalar_one_or_none()
    if user and user.phone:
        await message.answer(
            t(user.language.value, "thanks_registered", name=user.full_name),
            reply_markup=_menu(lambda k, **f: t(user.language.value, k, **f)),
        )
        await state.clear()
        return
    await state.set_state(Onboarding.choosing_language)
    await message.answer(
        i18n("welcome", business=settings.business_name),
        reply_markup=language_kb(),
    )


@router.callback_query(F.data.startswith("lang:"), Onboarding.choosing_language)
async def choose_language(cq: CallbackQuery, state: FSMContext) -> None:
    lang = cq.data.split(":", 1)[1]
    if lang not in {"uz", "ru", "en"}:
        await cq.answer()
        return
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        user = (
            await session.execute(select(User).where(User.telegram_id == cq.from_user.id))
        ).scalar_one_or_none()
        full_name = " ".join(filter(None, [cq.from_user.first_name, cq.from_user.last_name])).strip() or "Guest"
        if user is None:
            user = User(
                telegram_id=cq.from_user.id,
                full_name=full_name,
                username=cq.from_user.username,
                language=Language(lang),
            )
            session.add(user)
        else:
            user.language = Language(lang)
            user.username = cq.from_user.username
            user.full_name = full_name
        await session.commit()
    await cq.message.edit_reply_markup(reply_markup=None)
    await cq.message.answer(t(lang, "ask_phone"), reply_markup=phone_request_kb(t(lang, "share_phone_btn")))
    await state.set_state(Onboarding.asking_phone)
    await cq.answer()


@router.message(F.contact, Onboarding.asking_phone)
async def got_phone(message: Message, state: FSMContext) -> None:
    contact = message.contact
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        user = (
            await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        ).scalar_one_or_none()
        if user:
            user.phone = contact.phone_number
            await session.commit()
            lang = user.language.value
            name = user.full_name
        else:
            lang, name = "ru", "Guest"
    await state.clear()
    await message.answer(
        t(lang, "thanks_registered", name=name),
        reply_markup=main_menu_kb(t(lang, "menu_book"), t(lang, "menu_my"), t(lang, "menu_help")),
    )
