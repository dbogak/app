"""
Репозиторий платежей. Коллекция payments в MongoDB.
"""
from datetime import datetime
from typing import Any

from app.database.connection import get_database
from app.database.models import PAYMENT_COLLECTION


class PaymentRepository:
    def __init__(self) -> None:
        self._coll = None

    async def _collection(self):
        if self._coll is None:
            db = await get_database()
            self._coll = db[PAYMENT_COLLECTION]
        return self._coll

    async def ensure_indexes(self) -> None:
        coll = await self._collection()
        await coll.create_index([("telegram_id", 1), ("status", 1)])
        # У старых документов убираем tx_hash: null, чтобы sparse-индекс не считал их дубликатами
        await coll.update_many({"tx_hash": None}, {"$unset": {"tx_hash": ""}})
        # Уникальный sparse-индекс по tx_hash: в индекс попадают только документы с полем tx_hash (оплаченные)
        async for idx in coll.list_indexes():
            if idx.get("key") == {"tx_hash": 1}:
                await coll.drop_index(idx["name"])
                break
        await coll.create_index([("tx_hash", 1)], unique=True, sparse=True)

    async def create_invoice(
        self,
        *,
        telegram_id: int,
        product_name: str,
        product_code: str,
        period_key: str,
        amount_usdt: float,
        future_text: str,
    ) -> dict[str, Any]:
        coll = await self._collection()
        now = datetime.utcnow()
        # tx_hash не добавляем — появится только после оплаты (mark_paid). Так sparse-индекс не ругается на много инвойсов.
        doc: dict[str, Any] = {
            "telegram_id": telegram_id,
            "product_name": product_name,
            "product_code": product_code,  # "base" или "whales"
            "period_key": period_key,
            "amount_usdt": float(amount_usdt),
            "future_text": future_text,
            "status": "waiting",  # waiting | paid | cancelled
            "created_at": now,
            "updated_at": now,
        }
        result = await coll.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_last_waiting_for_user(self, telegram_id: int) -> dict | None:
        coll = await self._collection()
        return await coll.find_one(
            {"telegram_id": telegram_id, "status": "waiting"},
            sort=[("created_at", -1)],
        )

    async def find_by_tx_hash(self, tx_hash: str) -> dict | None:
        """Проверка: не использован ли этот хэш уже в другом платеже."""
        if not (tx_hash or "").strip():
            return None
        coll = await self._collection()
        return await coll.find_one({"tx_hash": tx_hash.strip()})

    async def mark_paid(self, *, invoice_id, tx_hash: str) -> None:
        coll = await self._collection()
        now = datetime.utcnow()
        await coll.update_one(
            {"_id": invoice_id},
            {
                "$set": {
                    "status": "paid",
                    "tx_hash": tx_hash.strip(),
                    "paid_at": now,
                    "updated_at": now,
                }
            },
        )

