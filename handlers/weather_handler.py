from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from api.weather_api import WeatherAPIError
from keyboards.menu_keyboard import cities_keyboard, main_menu_keyboard
from services.weather_service import WeatherService

router = Router()


def format_weather_message(weather):
    """Formats weather data into a user-friendly message."""
    return (
        f"Погода у місті {weather['city']}:\n"
        f"Температура: {weather['temperature']}°C\n"
        f"Стан: {weather['weather_status']}\n"
        f"Вологість: {weather['humidity']}%\n"
        f"Швидкість вітру: {weather['wind_speed']} м/с"
    )


@router.callback_query(F.data == "weather_now")
async def weather_now_handler(callback: CallbackQuery, state: FSMContext):
    """Shows the list of cities for current weather selection."""
    await state.clear()

    await callback.message.edit_text(
        "Оберіть місто України:",
        reply_markup=cities_keyboard("weather_city"),
    )

    await callback.answer()


@router.callback_query(F.data.startswith("weather_city|"))
async def selected_weather_city(callback: CallbackQuery, state: FSMContext):
    """Gets and displays weather for the selected city."""
    await state.clear()

    city_name = callback.data.split("|", 1)[1]

    try:
        weather = await WeatherService.get_weather_by_city(city_name)

        if not weather:
            await callback.message.edit_text(
                "Не вдалося отримати погоду.",
                reply_markup=main_menu_keyboard(),
            )
            await callback.answer()
            return

        await callback.message.edit_text(
            format_weather_message(weather),
            reply_markup=main_menu_keyboard(),
        )

    except WeatherAPIError:
        await callback.message.edit_text(
            "Не вдалося отримати погоду. Спробуйте пізніше.",
            reply_markup=main_menu_keyboard(),
        )

    except Exception:
        await callback.message.edit_text(
            "Сталася внутрішня помилка під час отримання погоди.",
            reply_markup=main_menu_keyboard(),
        )

    await callback.answer()
