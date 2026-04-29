from aiogram.types import CallbackQuery, Message

from database.db import get_user_by_telegram_id
from keyboards.menu_keyboard import main_menu_keyboard


async def get_user_or_show_error(source: CallbackQuery | Message):
    """Returns a user or shows an error message if the user is missing."""
    telegram_id = source.from_user.id
    user = get_user_by_telegram_id(telegram_id)

    if user:
        return user

    target = source.message if isinstance(source, CallbackQuery) else source

    await target.answer(
        "Користувача не знайдено.",
        reply_markup=main_menu_keyboard(),
    )

    return None
