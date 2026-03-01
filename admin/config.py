"""
Конфигурация админ-панели. Использует тот же .env, что и бот (из корня app/).
"""
from pathlib import Path

from decouple import Config, RepositoryEnv

_ROOT = Path(__file__).resolve().parent.parent
_env_file = _ROOT / ".env"
if _env_file.exists():
    _config = Config(RepositoryEnv(_env_file))
else:
    from decouple import config as _config

MONGODB_URI = _config("MONGODB_URI", default="mongodb://localhost:27017")
MONGODB_DB_NAME = _config("MONGODB_DB_NAME", default="marketbot")
USER_COLLECTION = "users"

SECRET_KEY = _config("ADMIN_SECRET_KEY", default="change-me-in-production")
