"""
Обработка /start. Регистрация/обновление пользователя в MongoDB и приветствие.
"""
from aiogram import Router, F
from aiogram.types import Message

from app.database import UserRepository
from app.texts import get_main_text
from app.keyboards import main_kb, main_kb_free

router = Router(name="start")


@router.message(F.text.startswith("/start"))
async def cmd_start(message: Message) -> None:
    user = message.from_user
    if not user:
        return

    repo = UserRepository()
    doc, created = await repo.upsert_from_telegram(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name or "",
        last_name=user.last_name,
        language_code=user.language_code,
        is_premium=user.is_premium or False,
    )

    text = get_main_text(user_name=user.username or user.first_name or "друг")
    if created:
        await message.answer(text, reply_markup=main_kb_free())
    else:
        await message.answer(text, reply_markup=main_kb())
