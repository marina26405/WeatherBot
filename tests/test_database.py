import sqlite3

import pytest

import database.db as db


@pytest.fixture
def temp_db(monkeypatch, tmp_path):
    db_path = tmp_path / "test_weather_bot.db"
    monkeypatch.setattr(db, "DB_NAME", str(db_path))
    db.init_db()
    return db_path


def test_init_db_creates_tables_and_fills_reference_data(temp_db):
    conn = sqlite3.connect(temp_db)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM cities")
    cities_count = cur.fetchone()[0]

    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name='notification_scheduler'"
    )
    scheduler_table = cur.fetchone()

    conn.close()

    assert cities_count > 0
    assert scheduler_table is not None


def test_add_user_and_get_user_by_telegram_id(temp_db):
    db.add_user(12345, "testuser", "Serhii")
    user = db.get_user_by_telegram_id(12345)

    assert user is not None
    assert user["telegram_id"] == 12345
    assert user["username"] == "testuser"
    assert user["first_name"] == "Serhii"


def test_add_user_is_idempotent(temp_db):
    db.add_user(12345, "testuser", "Serhii")
    db.add_user(12345, "testuser", "Serhii")

    conn = sqlite3.connect(temp_db)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE telegram_id = ?", (12345,))
    count = cur.fetchone()[0]
    conn.close()

    assert count == 1


def test_create_and_find_active_subscription(temp_db):
    db.add_user(1, "user1", "User")
    user = db.get_user_by_telegram_id(1)
    city = db.get_city_by_display_name("Київ")

    db.create_subscription(user["id"], city["id"], "09:00")

    assert db.subscription_exists(user["id"], city["id"], "09:00") is True

    subscriptions = db.get_subscriptions_by_user_id(user["id"])
    assert len(subscriptions) == 1
    assert subscriptions[0]["display_name"] == "Київ"
    assert subscriptions[0]["notification_time"] == "09:00"
    assert subscriptions[0]["is_active"] == 1


def test_deactivate_subscription_hides_it_from_active_list(temp_db):
    db.add_user(2, "user2", "User2")
    user = db.get_user_by_telegram_id(2)
    city = db.get_city_by_display_name("Львів")

    db.create_subscription(user["id"], city["id"], "10:30")
    subscriptions = db.get_subscriptions_by_user_id(user["id"])
    subscription_id = subscriptions[0]["id"]

    db.deactivate_subscription(subscription_id, user["id"])

    subscriptions_after = db.get_subscriptions_by_user_id(user["id"])
    assert subscriptions_after == []


def test_get_subscriptions_sorted_by_city_and_time(temp_db):
    db.add_user(3, "user3", "User3")
    user = db.get_user_by_telegram_id(3)

    kyiv = db.get_city_by_display_name("Київ")
    lviv = db.get_city_by_display_name("Львів")

    db.create_subscription(user["id"], kyiv["id"], "12:00")
    db.create_subscription(user["id"], kyiv["id"], "08:00")
    db.create_subscription(user["id"], lviv["id"], "09:00")

    subscriptions = db.get_subscriptions_by_user_id(user["id"])

    assert [
        (
            item["display_name"],
            item["notification_time"],
            item["is_active"],
        )
        for item in subscriptions
    ] == [
        ("Київ", "08:00", 1),
        ("Київ", "12:00", 1),
        ("Львів", "09:00", 1),
    ]


def test_get_active_subscriptions_can_filter_by_time(temp_db):
    db.add_user(10, "user10", "User10")
    user = db.get_user_by_telegram_id(10)

    kyiv = db.get_city_by_display_name("Київ")
    lviv = db.get_city_by_display_name("Львів")

    db.create_subscription(user["id"], kyiv["id"], "08:30")
    db.create_subscription(user["id"], lviv["id"], "09:00")

    filtered = db.get_active_subscriptions("08:30")

    assert len(filtered) == 1
    assert filtered[0]["display_name"] == "Київ"
    assert filtered[0]["notification_time"] == "08:30"
