"""
Модели документов MongoDB. Описание структуры без ORM.
"""
from datetime import datetime
from typing import Any

USER_COLLECTION = "users"
PAYMENT_COLLECTION = "payments"


def user_document_from_telegram(
    *,
    telegram_id: int,
    username: str | None,
    first_name: str,
    last_name: str | None = None,
    language_code: str | None = None,
    is_premium: bool = False,
) -> dict[str, Any]:
    """Формирует документ пользователя из данных Telegram (для создания/обновления)."""
    now = datetime.utcnow()
    return {
        "telegram_id": telegram_id,
        "username": username,
        "first_name": first_name,
        "last_name": last_name,
        "language_code": language_code,
        "is_premium": is_premium,
        "date_joined": now,
        "last_active_at": now,
        "discount": 0,
        "email": None,
        "comment": None,
        "reflink": None,
        "refsub": False,
        "created_at": now,
        "updated_at": now,
    }
