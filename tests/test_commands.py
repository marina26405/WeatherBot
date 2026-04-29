import asyncio

from handlers.subscription_handler import process_custom_time


class DummyState:
    def __init__(self, data=None):
        self._data = data or {}
        self.cleared = False

    async def get_data(self):
        return self._data

    async def clear(self):
        self.cleared = True


class DummyUser:
    def __init__(self, user_id=111, username="tester", first_name="Test"):
        self.id = user_id
        self.username = username
        self.first_name = first_name


class DummyMessage:
    def __init__(self, text, user_id=111):
        self.text = text
        self.from_user = DummyUser(user_id=user_id)
        self.answers = []

    async def answer(self, text, reply_markup=None):
        self.answers.append(
            {
                "text": text,
                "reply_markup": reply_markup,
            }
        )


def test_process_custom_time_rejects_wrong_format():
    message = DummyMessage("830")
    state = DummyState({"city_name": "Київ"})

    asyncio.run(process_custom_time(message, state))

    assert len(message.answers) == 1
    assert "Невірний формат часу" in message.answers[0]["text"]
    assert state.cleared is False


def test_process_custom_time_rejects_non_time_value():
    message = DummyMessage("ab:cd")
    state = DummyState({"city_name": "Київ"})

    asyncio.run(process_custom_time(message, state))

    assert len(message.answers) == 1
    assert "Невірний формат часу" in message.answers[0]["text"]
    assert state.cleared is False


def test_process_custom_time_rejects_out_of_range_time():
    message = DummyMessage("25:99")
    state = DummyState({"city_name": "Київ"})

    asyncio.run(process_custom_time(message, state))

    assert len(message.answers) == 1
    assert "Невірний формат часу" in message.answers[0]["text"]
    assert state.cleared is False


def test_process_custom_time_creates_subscription(monkeypatch):
    message = DummyMessage("08:30", user_id=111)
    state = DummyState({"city_name": "Київ"})

    monkeypatch.setattr(
        "handlers.subscription_handler.get_user_by_telegram_id",
        lambda telegram_id: {
            "id": 1,
            "telegram_id": telegram_id,
            "username": "tester",
            "first_name": "Test",
        },
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.get_city_by_display_name",
        lambda city_name: {
            "id": 2,
            "display_name": city_name,
            "api_name": "Kyiv",
        },
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.SubscriptionService.subscribe",
        lambda user_id, city_id, notification_time: True,
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.main_menu_keyboard",
        lambda: "MENU_KEYBOARD",
    )

    asyncio.run(process_custom_time(message, state))

    assert state.cleared is True
    assert len(message.answers) == 1
    assert "Підписку оформлено" in message.answers[0]["text"]
    assert "Київ" in message.answers[0]["text"]
    assert "08:30" in message.answers[0]["text"]
    assert message.answers[0]["reply_markup"] == "MENU_KEYBOARD"


def test_process_custom_time_returns_duplicate_message(monkeypatch):
    message = DummyMessage("08:30", user_id=111)
    state = DummyState({"city_name": "Київ"})

    monkeypatch.setattr(
        "handlers.subscription_handler.get_user_by_telegram_id",
        lambda telegram_id: {
            "id": 1,
            "telegram_id": telegram_id,
            "username": "tester",
            "first_name": "Test",
        },
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.get_city_by_display_name",
        lambda city_name: {
            "id": 2,
            "display_name": city_name,
            "api_name": "Kyiv",
        },
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.SubscriptionService.subscribe",
        lambda user_id, city_id, notification_time: False,
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.main_menu_keyboard",
        lambda: "MENU_KEYBOARD",
    )

    asyncio.run(process_custom_time(message, state))

    assert state.cleared is True
    assert len(message.answers) == 1
    assert "Така підписка вже існує" in message.answers[0]["text"]
    assert "Київ" in message.answers[0]["text"]
    assert "08:30" in message.answers[0]["text"]
    assert message.answers[0]["reply_markup"] == "MENU_KEYBOARD"


def test_process_custom_time_returns_error_when_user_or_city_missing(monkeypatch):
    message = DummyMessage("08:30", user_id=111)
    state = DummyState({"city_name": "Київ"})

    monkeypatch.setattr(
        "handlers.subscription_handler.get_user_by_telegram_id",
        lambda telegram_id: None,
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.get_city_by_display_name",
        lambda city_name: {
            "id": 2,
            "display_name": city_name,
            "api_name": "Kyiv",
        },
    )

    monkeypatch.setattr(
        "handlers.subscription_handler.main_menu_keyboard",
        lambda: "MENU_KEYBOARD",
    )

    asyncio.run(process_custom_time(message, state))

    assert state.cleared is True
    assert len(message.answers) == 1
    assert "Помилка збереження підписки." in message.answers[0]["text"]
    assert message.answers[0]["reply_markup"] == "MENU_KEYBOARD"
