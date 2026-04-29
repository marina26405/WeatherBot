import asyncio

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from database.db import init_db
from handlers.menu_handler import router
from services.scheduler_service import start_scheduler


async def main():
    """Starts the bot, initializes the database, and connects routers."""
    init_db()

    if not BOT_TOKEN:
        raise ValueError("Не налаштовано BOT_TOKEN")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    start_scheduler(bot)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
