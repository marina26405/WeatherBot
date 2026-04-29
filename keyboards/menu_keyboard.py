from functools import lru_cache

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from database.db import get_all_cities


def main_menu_keyboard():
    """Creates the main menu keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Погода зараз", callback_data="weather_now")],
            [InlineKeyboardButton(text="Оформити підписку", callback_data="subscribe")],
            [
                InlineKeyboardButton(
                    text="Мої підписки",
                    callback_data="my_subscriptions",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Скасувати підписку",
                    callback_data="unsubscribe_list",
                )
            ],
        ]
    )


@lru_cache(maxsize=1)
def _cached_city_names():
    """Returns cached city names from the database."""
    return tuple(city["display_name"] for city in get_all_cities())


def cities_keyboard(prefix):
    """Creates a city selection keyboard with a callback prefix."""
    buttons = []

    for city_name in _cached_city_names():
        buttons.append(
            [
                InlineKeyboardButton(
                    text=city_name,
                    callback_data=f"{prefix}|{city_name}",
                )
            ]
        )

    buttons.append([InlineKeyboardButton(text="Назад", callback_data="back_to_menu")])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def subscriptions_keyboard(subscriptions, action_prefix):
    """Creates a keyboard with user subscriptions."""
    buttons = []

    for subscription in subscriptions:
        button_text = (
            f"{subscription['display_name']} — "
            f"{subscription['notification_time']}"
        )

        buttons.append(
            [
                InlineKeyboardButton(
                    text=button_text,
                    callback_data=f"{action_prefix}|{subscription['id']}",
                )
            ]
        )

    buttons.append([InlineKeyboardButton(text="Назад", callback_data="back_to_menu")])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def unsubscribe_confirm_keyboard(subscription_id):
    """Creates a keyboard for unsubscribe confirmation."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Так",
                    callback_data=f"unsubscribe_yes|{subscription_id}",
                )
            ],
            [InlineKeyboardButton(text="Ні", callback_data="unsubscribe_list")],
        ]
    )


def custom_time_keyboard(city_name):
    """Creates a keyboard for custom notification time input."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Ввести свій час",
                    callback_data=f"custom_time|{city_name}",
                )
            ],
            [InlineKeyboardButton(text="Назад", callback_data="subscribe")],
        ]
    )
