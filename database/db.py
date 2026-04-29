import sqlite3
from contextlib import closing

from config import DB_NAME
from database.constants import UKRAINIAN_CITIES


def get_connection():
    """Creates and returns a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates database tables and fills reference city data."""
    with closing(get_connection()) as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                first_name TEXT
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                display_name TEXT NOT NULL UNIQUE,
                api_name TEXT NOT NULL,
                country TEXT NOT NULL DEFAULT 'UA'
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS weather_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_id INTEGER NOT NULL,
                temperature REAL,
                weather_status TEXT,
                humidity INTEGER,
                wind_speed REAL,
                FOREIGN KEY (city_id) REFERENCES cities(id)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                city_id INTEGER NOT NULL,
                notification_time TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (city_id) REFERENCES cities(id)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS notification_scheduler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subscription_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (subscription_id) REFERENCES subscriptions(id)
            )
            """
        )

        cursor.execute("SELECT COUNT(*) AS total FROM cities")
        count = cursor.fetchone()["total"]

        if count == 0:
            cursor.executemany(
                """
                INSERT INTO cities (display_name, api_name, country)
                VALUES (?, ?, ?)
                """,
                [
                    (city["display_name"], city["api_name"], "UA")
                    for city in UKRAINIAN_CITIES
                ],
            )

        conn.commit()


def add_user(telegram_id, username, first_name):
    """Adds a Telegram user if the user does not exist."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO users (telegram_id, username, first_name)
            VALUES (?, ?, ?)
            """,
            (telegram_id, username, first_name),
        )

        conn.commit()


def get_user_by_telegram_id(telegram_id):
    """Returns a user by Telegram id."""
    with closing(get_connection()) as conn:
        return conn.execute(
            """
            SELECT id, telegram_id, username, first_name
            FROM users
            WHERE telegram_id = ?
            """,
            (telegram_id,),
        ).fetchone()


def get_all_cities():
    """Returns all available cities sorted by display name."""
    with closing(get_connection()) as conn:
        return conn.execute(
            """
            SELECT id, display_name
            FROM cities
            ORDER BY display_name
            """
        ).fetchall()


def get_city_by_display_name(city_name):
    """Returns a city by its Ukrainian display name."""
    with closing(get_connection()) as conn:
        return conn.execute(
            """
            SELECT id, display_name, api_name
            FROM cities
            WHERE display_name = ?
            """,
            (city_name,),
        ).fetchone()


def save_weather(city_id, temperature, weather_status, humidity, wind_speed):
    """Saves the latest weather data for a city."""
    with closing(get_connection()) as conn:
        conn.execute(
            "DELETE FROM weather_info WHERE city_id = ?",
            (city_id,),
        )

        conn.execute(
            """
            INSERT INTO weather_info
            (city_id, temperature, weather_status, humidity, wind_speed)
            VALUES (?, ?, ?, ?, ?)
            """,
            (city_id, temperature, weather_status, humidity, wind_speed),
        )

        conn.commit()


def create_subscription(user_id, city_id, notification_time):
    """Creates an active weather subscription."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            INSERT INTO subscriptions
            (user_id, city_id, notification_time, is_active)
            VALUES (?, ?, ?, 1)
            """,
            (user_id, city_id, notification_time),
        )

        conn.commit()


def subscription_exists(user_id, city_id, notification_time):
    """Checks whether an active subscription already exists."""
    with closing(get_connection()) as conn:
        result = conn.execute(
            """
            SELECT id
            FROM subscriptions
            WHERE user_id = ?
              AND city_id = ?
              AND notification_time = ?
              AND is_active = 1
            """,
            (user_id, city_id, notification_time),
        ).fetchone()

        return result is not None


def get_subscriptions_by_user_id(user_id):
    """Returns all active subscriptions of a user."""
    with closing(get_connection()) as conn:
        return conn.execute(
            """
            SELECT s.id, c.display_name, s.notification_time, s.is_active
            FROM subscriptions s
            JOIN cities c ON s.city_id = c.id
            WHERE s.user_id = ?
              AND s.is_active = 1
            ORDER BY c.display_name, s.notification_time
            """,
            (user_id,),
        ).fetchall()


def get_subscription_by_id(subscription_id, user_id):
    """Returns a subscription by subscription id and user id."""
    with closing(get_connection()) as conn:
        return conn.execute(
            """
            SELECT s.id, c.display_name, s.notification_time, s.is_active
            FROM subscriptions s
            JOIN cities c ON s.city_id = c.id
            WHERE s.id = ?
              AND s.user_id = ?
            """,
            (subscription_id, user_id),
        ).fetchone()


def deactivate_subscription(subscription_id, user_id):
    """Marks a subscription as inactive."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            UPDATE subscriptions
            SET is_active = 0
            WHERE id = ?
              AND user_id = ?
            """,
            (subscription_id, user_id),
        )

        conn.commit()


def get_active_subscriptions(notification_time=None):
    """Returns active subscriptions, optionally filtered by time."""
    with closing(get_connection()) as conn:
        query = """
            SELECT
                s.id,
                u.telegram_id,
                c.display_name,
                c.api_name,
                s.notification_time
            FROM subscriptions s
            JOIN users u ON s.user_id = u.id
            JOIN cities c ON s.city_id = c.id
            WHERE s.is_active = 1
        """

        params = []

        if notification_time is not None:
            query += " AND s.notification_time = ?"
            params.append(notification_time)

        return conn.execute(query, params).fetchall()


def update_scheduler_status(subscription_id, status):
    """Writes scheduler message sending status to the database."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            INSERT INTO notification_scheduler (subscription_id, status)
            VALUES (?, ?)
            """,
            (subscription_id, status),
        )

        conn.commit()
