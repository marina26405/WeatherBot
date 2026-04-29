import os
from dotenv import load_dotenv

load_dotenv()

# FIX (п.1 review): секрети більше не зберігаються у вихідному коді.
# Значення беруться зі змінних середовища.
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
DB_NAME = os.getenv("DB_NAME", "weather_bot.db")
