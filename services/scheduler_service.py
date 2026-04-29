from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from api.weather_api import WeatherAPIError
from database.db import get_active_subscriptions, update_scheduler_status
from services.weather_service import WeatherService

scheduler = AsyncIOScheduler()


def format_scheduled_weather_message(weather):
    """Formats scheduled weather notification text."""
    return (
        f"Щоденна погода для міста {weather['city']}:\n"
        f"Температура: {weather['temperature']}°C\n"
        f"Стан: {weather['weather_status']}\n"
        f"Вологість: {weather['humidity']}%\n"
        f"Швидкість вітру: {weather['wind_speed']} м/с"
    )


async def send_scheduled_weather(bot):
    """Sends scheduled weather messages to users."""
    current_time = datetime.now().strftime("%H:%M")
    subscriptions = get_active_subscriptions(current_time)

    for subscription in subscriptions:
        subscription_id = subscription["id"]
        telegram_id = subscription["telegram_id"]
        city_name = subscription["display_name"]

        try:
            weather = await WeatherService.get_weather_by_city(city_name)

            if weather:
                text = format_scheduled_weather_message(weather)
                await bot.send_message(telegram_id, text)
                update_scheduler_status(subscription_id, "sent")

        except WeatherAPIError:
            update_scheduler_status(subscription_id, "weather_api_error")

        except Exception:
            update_scheduler_status(subscription_id, "error")


def start_scheduler(bot):
    """Starts the scheduler for checking weather subscriptions."""
    scheduler.add_job(
        send_scheduled_weather,
        "interval",
        minutes=1,
        args=[bot],
    )

    scheduler.start()
