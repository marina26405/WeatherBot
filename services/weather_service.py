from api.weather_api import WeatherAPI, WeatherAPIError
from database.db import get_city_by_display_name, save_weather


class WeatherService:
    """Contains business logic for weather processing."""

    @staticmethod
    def validate_weather_response(data):
        """Checks whether the weather API response has required fields."""
        required_fields = ["main", "weather", "wind"]

        for field in required_fields:
            if field not in data:
                raise WeatherAPIError(f"Некоректна відповідь API: {data}")

    @staticmethod
    def build_weather_result(city, data):
        """Builds a normalized weather dictionary for the application."""
        return {
            "city": city["display_name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "weather_status": data["weather"][0]["description"],
        }

    @staticmethod
    async def get_weather_by_city(city_name):
        """Gets weather by city name and saves it to the database."""
        city = get_city_by_display_name(city_name)

        if not city:
            return None

        data = await WeatherAPI.get_weather(city["api_name"])

        WeatherService.validate_weather_response(data)

        weather = WeatherService.build_weather_result(city, data)

        save_weather(
            city["id"],
            weather["temperature"],
            weather["weather_status"],
            weather["humidity"],
            weather["wind_speed"],
        )

        return weather
