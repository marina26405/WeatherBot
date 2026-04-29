import asyncio

import pytest

from api.weather_api import WeatherAPIError
from services.subscription_service import SubscriptionService
from services.weather_service import WeatherService


def test_weather_service_returns_weather(monkeypatch):
    monkeypatch.setattr(
        "services.weather_service.get_city_by_display_name",
        lambda city_name: {"id": 1, "display_name": "Київ", "api_name": "Kyiv"},
    )

    async def fake_get_weather(api_name):
        assert api_name == "Kyiv"
        return {
            "main": {"temp": 21.5, "humidity": 65},
            "weather": [{"description": "ясно"}],
            "wind": {"speed": 3.4},
        }

    monkeypatch.setattr(
        "services.weather_service.WeatherAPI.get_weather",
        fake_get_weather,
    )

    saved = {}

    def fake_save_weather(city_id, temperature, weather_status, humidity, wind_speed):
        saved["city_id"] = city_id
        saved["temperature"] = temperature
        saved["weather_status"] = weather_status
        saved["humidity"] = humidity
        saved["wind_speed"] = wind_speed

    monkeypatch.setattr("services.weather_service.save_weather", fake_save_weather)

    result = asyncio.run(WeatherService.get_weather_by_city("Київ"))

    assert result == {
        "city": "Київ",
        "temperature": 21.5,
        "humidity": 65,
        "wind_speed": 3.4,
        "weather_status": "ясно",
    }

    assert saved == {
        "city_id": 1,
        "temperature": 21.5,
        "weather_status": "ясно",
        "humidity": 65,
        "wind_speed": 3.4,
    }


def test_weather_service_returns_none_for_unknown_city(monkeypatch):
    monkeypatch.setattr(
        "services.weather_service.get_city_by_display_name",
        lambda city_name: None,
    )

    result = asyncio.run(WeatherService.get_weather_by_city("Невідоме місто"))
    assert result is None


def test_weather_service_raises_error_on_invalid_api_response(monkeypatch):
    monkeypatch.setattr(
        "services.weather_service.get_city_by_display_name",
        lambda city_name: {"id": 1, "display_name": "Київ", "api_name": "Kyiv"},
    )

    async def fake_get_weather(api_name):
        return {"wrong": "data"}

    monkeypatch.setattr(
        "services.weather_service.WeatherAPI.get_weather",
        fake_get_weather,
    )

    with pytest.raises(WeatherAPIError, match="Некоректна відповідь API"):
        asyncio.run(WeatherService.get_weather_by_city("Київ"))


def test_subscription_service_subscribe_creates_subscription(monkeypatch):
    monkeypatch.setattr(
        "services.subscription_service.subscription_exists",
        lambda user_id, city_id, notification_time: False,
    )

    created = {}

    def fake_create_subscription(user_id, city_id, notification_time):
        created["user_id"] = user_id
        created["city_id"] = city_id
        created["notification_time"] = notification_time

    monkeypatch.setattr(
        "services.subscription_service.create_subscription",
        fake_create_subscription,
    )

    result = SubscriptionService.subscribe(1, 2, "08:30")

    assert result is True
    assert created == {
        "user_id": 1,
        "city_id": 2,
        "notification_time": "08:30",
    }


def test_subscription_service_subscribe_returns_false_for_duplicate(monkeypatch):
    monkeypatch.setattr(
        "services.subscription_service.subscription_exists",
        lambda user_id, city_id, notification_time: True,
    )

    called = {"create_called": False}

    def fake_create_subscription(*args, **kwargs):
        called["create_called"] = True

    monkeypatch.setattr(
        "services.subscription_service.create_subscription",
        fake_create_subscription,
    )

    result = SubscriptionService.subscribe(1, 2, "08:30")

    assert result is False
    assert called["create_called"] is False


def test_subscription_service_unsubscribe_calls_deactivate(monkeypatch):
    called = {}

    def fake_deactivate_subscription(subscription_id, user_id):
        called["subscription_id"] = subscription_id
        called["user_id"] = user_id

    monkeypatch.setattr(
        "services.subscription_service.deactivate_subscription",
        fake_deactivate_subscription,
    )

    SubscriptionService.unsubscribe(10, 99)

    assert called == {
        "subscription_id": 10,
        "user_id": 99,
    }
