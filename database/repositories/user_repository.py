"""
Репозиторий пользователей. Работа с коллекцией users в MongoDB.
"""
from datetime import datetime
from typing import Any

from app.database.connection import get_database
from app.database.models import USER_COLLECTION, user_document_from_telegram


class UserRepository:
    def __init__(self):
        self._coll = None

    async def _collection(self):
        if self._coll is None:
            db = await get_database()
            self._coll = db[USER_COLLECTION]
        return self._coll

    async def ensure_indexes(self) -> None:
        """Создаёт уникальный индекс по telegram_id."""
        coll = await self._collection()
        await coll.create_index("telegram_id", unique=True)

    async def get_by_telegram_id(self, telegram_id: int) -> dict | None:
        """Найти пользователя по telegram_id."""
        coll = await self._collection()
        return await coll.find_one({"telegram_id": telegram_id})

    async def upsert_from_telegram(
        self,
        *,
        telegram_id: int,
        username: str | None,
        first_name: str,
        last_name: str | None = None,
        language_code: str | None = None,
        is_premium: bool = False,
    ) -> tuple[dict, bool]:
        """
        Создаёт пользователя, если его нет, иначе обновляет last_active_at и username/name.
        Возвращает (документ пользователя, создан_ли_сейчас).
        """
        coll = await self._collection()
        now = datetime.utcnow()
        doc = user_document_from_telegram(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code,
            is_premium=is_premium,
        )
        existing = await coll.find_one({"telegram_id": telegram_id})
        if existing is None:
            await coll.insert_one(doc)
            return doc, True
        update = {
            "$set": {
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "language_code": language_code,
                "is_premium": is_premium,
                "last_active_at": now,
                "updated_at": now,
            }
        }
        await coll.update_one({"telegram_id": telegram_id}, update)
        updated = await coll.find_one({"telegram_id": telegram_id})
        return updated, False
