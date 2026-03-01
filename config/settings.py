"""
Конфигурация приложения. Переменные из .env или значения по умолчанию.
"""
from dataclasses import dataclass
from decouple import config as _config


@dataclass(frozen=True)
class Settings:
    BOT_TOKEN: str
    MONGODB_URI: str
    MONGODB_DB_NAME: str
    RECIPIENT_USDT_TRC20: str
    RECIPIENT_USDT_BEP20: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            BOT_TOKEN=_config("BOT_TOKEN", default=""),
            MONGODB_URI=_config("MONGODB_URI", default="mongodb://localhost:27017"),
            MONGODB_DB_NAME=_config("MONGODB_DB_NAME", default="marketbot"),
            RECIPIENT_USDT_TRC20=_config("RECIPIENT_USDT_TRC20", default=""),
            RECIPIENT_USDT_BEP20=_config("RECIPIENT_USDT_BEP20", default=""),
        )


settings = Settings.from_env()
