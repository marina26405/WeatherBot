from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database.db import add_user, get_user_by_telegram_id
from keyboards.menu_keyboard import main_menu_keyboard
from utils.messages import WELCOME_TEXT

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    """Handles the /start command and registers a new user."""
    await state.clear()

    existing_user = get_user_by_telegram_id(message.from_user.id)

    if not existing_user:
        add_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )

    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_handler(callback: CallbackQuery, state: FSMContext):
    """Returns the user to the main menu."""
    await state.clear()

    await callback.message.edit_text(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
    )

    await callback.answer()
