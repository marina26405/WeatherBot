from aiogram import Router

from handlers.base_handler import router as base_router
from handlers.subscription_handler import router as subscription_router
from handlers.weather_handler import router as weather_router

router = Router()

router.include_router(base_router)
router.include_router(weather_router)
router.include_router(subscription_router)
