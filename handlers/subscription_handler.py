from datetime import datetime

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from database.db import get_city_by_display_name, get_user_by_telegram_id
from handlers.common import get_user_or_show_error
from keyboards.menu_keyboard import (
    cities_keyboard,
    custom_time_keyboard,
    main_menu_keyboard,
    subscriptions_keyboard,
    unsubscribe_confirm_keyboard,
)
from services.subscription_service import SubscriptionService

router = Router()


class SubscriptionState(StatesGroup):
    """Stores states for subscription creation."""

    waiting_for_custom_time = State()


def parse_notification_time(user_input: str):
    """Parses user input and returns time in HH:MM format."""
    try:
        parsed_time = datetime.strptime(user_input.strip(), "%H:%M")
        return parsed_time.strftime("%H:%M")
    except ValueError:
        return None


def format_subscription_created_message(city_name, notification_time):
    """Formats a message about successful subscription creation."""
    return f"Підписку оформлено.\nМісто: {city_name}\nЧас: {notification_time}"


def format_subscription_duplicate_message(city_name, notification_time):
    """Formats a message about an already existing subscription."""
    return (
        f"Така підписка вже існує.\n"
        f"Місто: {city_name}\n"
        f"Час: {notification_time}"
    )


@router.callback_query(F.data == "subscribe")
async def subscribe_handler(callback: CallbackQuery, state: FSMContext):
    """Shows the city list for creating a subscription."""
    await state.clear()

    await callback.message.edit_text(
        "Оберіть місто для нової підписки:",
        reply_markup=cities_keyboard("subscribe_city"),
    )

    await callback.answer()


@router.callback_query(F.data == "my_subscriptions")
async def my_subscriptions_handler(callback: CallbackQuery, state: FSMContext):
    """Shows active subscriptions of the current user."""
    await state.clear()

    user = await get_user_or_show_error(callback)

    if not user:
        await callback.answer()
        return

    subscriptions = SubscriptionService.get_subscriptions(user["id"])

    if not subscriptions:
        await callback.message.edit_text(
            "У вас немає активних підписок.",
            reply_markup=main_menu_keyboard(),
        )
    else:
        await callback.message.edit_text(
            "Оберіть підписку для перегляду:",
            reply_markup=subscriptions_keyboard(
                subscriptions,
                "subscription_info",
            ),
        )

    await callback.answer()


@router.callback_query(F.data.startswith("subscription_info|"))
async def subscription_info_handler(callback: CallbackQuery, state: FSMContext):
    """Shows detailed information about one subscription."""
    await state.clear()

    subscription_id = int(callback.data.split("|")[1])

    user = await get_user_or_show_error(callback)

    if not user:
        await callback.answer()
        return

    subscription = SubscriptionService.get_subscription_by_id(
        subscription_id,
        user["id"],
    )

    if not subscription or subscription["is_active"] == 0:
        await callback.message.edit_text(
            "Підписку не знайдено.",
            reply_markup=main_menu_keyboard(),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        f"Інформація про підписку:\n\n"
        f"Місто: {subscription['display_name']}\n"
        f"Час сповіщення: {subscription['notification_time']}",
        reply_markup=main_menu_keyboard(),
    )

    await callback.answer()


@router.callback_query(F.data == "unsubscribe_list")
async def unsubscribe_list_handler(callback: CallbackQuery, state: FSMContext):
    """Shows the list of subscriptions available for cancellation."""
    await state.clear()

    user = await get_user_or_show_error(callback)

    if not user:
        await callback.answer()
        return

    subscriptions = SubscriptionService.get_subscriptions(user["id"])

    if not subscriptions:
        await callback.message.edit_text(
            "У вас немає активних підписок.",
            reply_markup=main_menu_keyboard(),
        )
    else:
        await callback.message.edit_text(
            "Оберіть підписку, яку хочете скасувати:",
            reply_markup=subscriptions_keyboard(
                subscriptions,
                "unsubscribe_confirm",
            ),
        )

    await callback.answer()


@router.callback_query(F.data.startswith("unsubscribe_confirm|"))
async def unsubscribe_confirm_handler(callback: CallbackQuery, state: FSMContext):
    """Asks the user to confirm subscription cancellation."""
    await state.clear()

    subscription_id = int(callback.data.split("|")[1])

    user = await get_user_or_show_error(callback)

    if not user:
        await callback.answer()
        return

    subscription = SubscriptionService.get_subscription_by_id(
        subscription_id,
        user["id"],
    )

    if not subscription or subscription["is_active"] == 0:
        await callback.message.edit_text(
            "Підписку не знайдено.",
            reply_markup=main_menu_keyboard(),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        f"Ви впевнені, що хочете скасувати підписку?\n\n"
        f"Місто: {subscription['display_name']}\n"
        f"Час: {subscription['notification_time']}",
        reply_markup=unsubscribe_confirm_keyboard(subscription_id),
    )

    await callback.answer()


@router.callback_query(F.data.startswith("unsubscribe_yes|"))
async def unsubscribe_yes_handler(callback: CallbackQuery, state: FSMContext):
    """Cancels the selected subscription."""
    await state.clear()

    subscription_id = int(callback.data.split("|")[1])

    user = await get_user_or_show_error(callback)

    if not user:
        await callback.answer()
        return

    SubscriptionService.unsubscribe(subscription_id, user["id"])

    await callback.message.edit_text(
        "Підписку скасовано.",
        reply_markup=main_menu_keyboard(),
    )

    await callback.answer()


@router.callback_query(F.data.startswith("subscribe_city|"))
async def selected_subscribe_city(callback: CallbackQuery, state: FSMContext):
    """Shows time input action for the selected subscription city."""
    await state.clear()

    city_name = callback.data.split("|", 1)[1]

    await callback.message.edit_text(
        f"Оберіть дію для підписки на місто {city_name}:\n\n"
        f"Натисніть кнопку нижче, щоб ввести свій час у форматі ГГ:ХХ.",
        reply_markup=custom_time_keyboard(city_name),
    )

    await callback.answer()


@router.callback_query(F.data.startswith("custom_time|"))
async def custom_time_handler(callback: CallbackQuery, state: FSMContext):
    """Switches the user to custom notification time input."""
    city_name = callback.data.split("|", 1)[1]

    await state.set_state(SubscriptionState.waiting_for_custom_time)
    await state.update_data(city_name=city_name)

    await callback.message.edit_text(
        f"Введіть час розсилки для міста {city_name} у форматі ГГ:ХХ\n"
        f"Наприклад: 08:30"
    )

    await callback.answer()


@router.message(SubscriptionState.waiting_for_custom_time)
async def process_custom_time(message: Message, state: FSMContext):
    """Processes custom time input and creates a subscription."""
    notification_time = parse_notification_time(message.text)

    if not notification_time:
        await message.answer("Невірний формат часу. Введіть час у форматі ГГ:ХХ")
        return

    data = await state.get_data()
    city_name = data.get("city_name")

    user = get_user_by_telegram_id(message.from_user.id)
    city = get_city_by_display_name(city_name)

    if not user or not city:
        await state.clear()

        await message.answer(
            "Помилка збереження підписки.",
            reply_markup=main_menu_keyboard(),
        )

        return

    created = SubscriptionService.subscribe(
        user["id"],
        city["id"],
        notification_time,
    )

    await state.clear()

    if not created:
        await message.answer(
            format_subscription_duplicate_message(city_name, notification_time),
            reply_markup=main_menu_keyboard(),
        )
        return

    await message.answer(
        format_subscription_created_message(city_name, notification_time),
        reply_markup=main_menu_keyboard(),
    )
