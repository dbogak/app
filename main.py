"""
Точка входа. Запуск бота, подключение к MongoDB, регистрация роутеров.
"""
import asyncio
import logging
import sys
from pathlib import Path

# Чтобы импорт app.* работал при запуске из папки app (py main.py)
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from app.bot import bot, dp
from app.handlers import routers
from app.database import UserRepository, PaymentRepository, close_mongo

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def on_startup() -> None:
    user_repo = UserRepository()
    payment_repo = PaymentRepository()
    await user_repo.ensure_indexes()
    await payment_repo.ensure_indexes()
    logger.info("MongoDB indexes ensured.")


async def on_shutdown() -> None:
    await close_mongo()
    logger.info("MongoDB connection closed.")


async def main() -> None:
    await on_startup()
    await bot.delete_webhook(drop_pending_updates=True)

    for router in routers:
        dp.include_router(router)

    try:
        await dp.start_polling(bot)
    finally:
        await on_shutdown()


if __name__ == "__main__":
    asyncio.run(main())
