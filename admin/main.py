"""
Админ-панель: отдельное Flask-приложение.
Запуск из корня app: python -m admin.main
или: python admin/main.py
"""
import sys
from pathlib import Path

# Корень app/ в PYTHONPATH для импортов
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from flask import Flask, render_template, request, url_for
from pymongo import MongoClient

from admin.config import MONGODB_URI, MONGODB_DB_NAME, USER_COLLECTION, SECRET_KEY

app = Flask(
    __name__,
    template_folder=Path(__file__).resolve().parent / "templates",
    static_folder=Path(__file__).resolve().parent / "static",
)
app.secret_key = SECRET_KEY

PER_PAGE = 25


def get_db():
    client = MongoClient(MONGODB_URI)
    return client[MONGODB_DB_NAME]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/users")
def users():
    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(5, request.args.get("per_page", PER_PAGE, type=int)))
    db = get_db()
    coll = db[USER_COLLECTION]
    total = coll.count_documents({})
    total_pages = (total + per_page - 1) // per_page if total else 1
    page = min(page, total_pages) if total_pages else 1
    skip = (page - 1) * per_page
    cursor = coll.find({}).sort("created_at", -1).skip(skip).limit(per_page)
    user_list = list(cursor)
    # Сериализация для шаблона (ObjectId, datetime -> str)
    for u in user_list:
        u["_id"] = str(u.get("_id"))
        for key in ("date_joined", "last_active_at", "created_at", "updated_at"):
            if key in u and u[key]:
                u[key] = u[key].strftime("%d.%m.%Y %H:%M") if hasattr(u[key], "strftime") else str(u[key])
    return render_template(
        "users.html",
        users=user_list,
        page=page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)
