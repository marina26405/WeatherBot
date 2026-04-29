import aiohttp

from config import WEATHER_API_KEY


class WeatherAPIError(Exception):
    """Represents an error during weather API processing."""


class WeatherAPI:
    """Works with the external OpenWeather API."""

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    @staticmethod
    async def get_weather(api_city_name):
        """Gets current weather data for a selected Ukrainian city."""
        if not WEATHER_API_KEY:
            raise WeatherAPIError("Не налаштовано WEATHER_API_KEY")

        params = {
            "q": f"{api_city_name},UA",
            "appid": WEATHER_API_KEY,
            "units": "metric",
            "lang": "ua",
        }

        try:
            timeout = aiohttp.ClientTimeout(total=10)

            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    WeatherAPI.BASE_URL,
                    params=params,
                ) as response:
                    response.raise_for_status()
                    return await response.json()

        except (aiohttp.ClientError, TimeoutError) as exc:
            raise WeatherAPIError(
                "Не вдалося отримати дані про погоду"
            ) from exc
