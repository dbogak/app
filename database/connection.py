"""
Подключение к MongoDB. Локальная БД по умолчанию.
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def get_database() -> AsyncIOMotorDatabase:
    """Возвращает экземпляр БД. При первом вызове создаёт подключение."""
    global _client, _db
    if _db is None:
        _client = AsyncIOMotorClient(settings.MONGODB_URI)
        _db = _client[settings.MONGODB_DB_NAME]
    return _db


async def close_mongo() -> None:
    """Закрывает соединение с MongoDB."""
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None
