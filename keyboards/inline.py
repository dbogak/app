# Все инлайн-клавиатуры бота (из старого проекта)

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="БЕСПЛАТНЫЙ ДОСТУП", callback_data="menu:free_access")],
        [InlineKeyboardButton(text="БАЗА ЗА 39$ / МЕСЯЦ", callback_data="menu:base")],
        [InlineKeyboardButton(text="КЛУБ КИТОВ", callback_data="menu:whales")],
        [
            InlineKeyboardButton(text="Мои доступы", callback_data="menu:access"),
            InlineKeyboardButton(text="Контакты", callback_data="menu:contacts"),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def main_kb_free() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="БЕСПЛАТНЫЙ ДОСТУП", callback_data="menu:free_access")],
        [InlineKeyboardButton(text="БАЗА ЗА 39$ / МЕСЯЦ", callback_data="menu:base")],
        [InlineKeyboardButton(text="КЛУБ КИТОВ", callback_data="menu:whales")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def free_access_kb(data_list: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in data_list:
        builder.button(text=item.capitalize(), callback_data=f"menu:add:{item}")
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="В главное меню", callback_data="menu:"))
    return builder.as_markup()


def period_base_kb() -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="Месяц", callback_data="menu:buy:base:month"),
            InlineKeyboardButton(text="Квартал", callback_data="menu:buy:base:3months"),
        ],
        [
            InlineKeyboardButton(text="Полгода", callback_data="menu:buy:base:six_months"),
            InlineKeyboardButton(text="Год", callback_data="menu:buy:base:one_year"),
        ],
        [InlineKeyboardButton(text="Навсегда", callback_data="menu:buy:base:full_access")],
        [InlineKeyboardButton(text="Главное меню", callback_data="menu:")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def period_whales_kb() -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="Квартал", callback_data="menu:buy:whales:3months"),
            InlineKeyboardButton(text="Полгода", callback_data="menu:buy:whales:six_months"),
        ],
        [
            InlineKeyboardButton(text="Год", callback_data="menu:buy:whales:one_year"),
            InlineKeyboardButton(text="Навсегда", callback_data="menu:buy:whales:full_access"),
        ],
        [InlineKeyboardButton(text="Главное меню", callback_data="menu:")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def nothing_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="КУПИТЬ БАЗУ", callback_data="menu:base")],
        [InlineKeyboardButton(text="КУПИТЬ КЛУБ КИТОВ", callback_data="menu:whales")],
        [InlineKeyboardButton(text="Главное меню", callback_data="menu:")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def cabinet_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="База", callback_data="mememe")],
        [
            InlineKeyboardButton(text="Каналы", callback_data="menu:access:channels"),
            InlineKeyboardButton(text="Курсы", callback_data="menu:access:courses"),
        ],
        [InlineKeyboardButton(text="Вернуться в меню", callback_data="menu:")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def access_base_menu_base_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="ОСНОВНОЙ КАНАЛ", url="https://t.me/+kX4gt9eJMjAyZWZi")],
        [InlineKeyboardButton(text="ЧАТ СООБЩЕСТВА", url="https://t.me/+60qbDib7G_MzNDIy")],
        [InlineKeyboardButton(text="МЕТОДИЧКА ГЛАВКОМА", url="https://t.me/+3brBS6rcC1Q4ZjRi")],
        [InlineKeyboardButton(text="Назад", callback_data="menu:access")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def access_base_menu_whales_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="ОСНОВНОЙ КАНАЛ", url="https://t.me/+xZYhW1R-o1hhMTli")],
        [InlineKeyboardButton(text="ЧАТ СООБЩЕСТВА", url="https://t.me/+T3Vxj1zg5A02ZTdi")],
        [InlineKeyboardButton(text="МЕТОДИЧКА ГЛАВКОМА", url="https://t.me/+3brBS6rcC1Q4ZjRi")],
        [InlineKeyboardButton(text="Назад", callback_data="menu:access")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def whales_menu_copytrade_kb() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="👉🏽ПОДКЛЮЧИТЬСЯ", url="tg://user?id=7692903207")],
        [InlineKeyboardButton(text="Назад", callback_data="menu:access")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


# --- Админ ---

def admin_start_kb() -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="USER-CONTROL", callback_data="admin:menu:user"),
            InlineKeyboardButton(text="РАССРОЧКИ", callback_data="admin:installments"),
        ],
        [InlineKeyboardButton(text="РАССЫЛКА", callback_data="admin:mailing")],
        [InlineKeyboardButton(text="БОНУСЫ", callback_data="admin:menu:bonuses")],
        [InlineKeyboardButton(text="👉🏽 ГЛАВНОЕ МЕНЮ БОТА", callback_data="menu:")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def admin_menu_kb() -> InlineKeyboardMarkup:
    kb = [[InlineKeyboardButton(text="Назад", callback_data="admin:menu")]]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def admin_menu_bonuses_kb() -> InlineKeyboardMarkup:
    kb = [[InlineKeyboardButton(text="Назад", callback_data="admin:menu:bonuses")]]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def find_user_kb(user_id: int | str) -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="ВЫДАТЬ", callback_data=f"admin:give_sub:{user_id}"),
            InlineKeyboardButton(text="ЗАБРАТЬ", callback_data=f"admin:abort_sub:{user_id}"),
        ],
        [
            InlineKeyboardButton(text="ЗАБАНИТЬ", callback_data=f"admin:ban:{user_id}"),
            InlineKeyboardButton(text="РАЗБАНИТЬ", callback_data=f"admin:unban:{user_id}"),
        ],
        [InlineKeyboardButton(text="ВЫДАТЬ РАССРОЧКУ", callback_data=f"admin:give_sub:{user_id}:installment")],
        [
            InlineKeyboardButton(text="Добавить email", callback_data=f"admin:add:email:{user_id}"),
            InlineKeyboardButton(text="Добавить комент", callback_data=f"admin:add:comment:{user_id}"),
        ],
        [InlineKeyboardButton(text="Обновить информацию", callback_data=f"admin:user:{user_id}")],
        [InlineKeyboardButton(text="Прикрепить хэш", callback_data=f"admin:add_hash:{user_id}")],
        [InlineKeyboardButton(text="ВЕРНУТЬСЯ В ПАНЕЛЬ", callback_data="admin:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def give_sub_kb(user_id: int | str, installment: bool = False) -> InlineKeyboardMarkup:
    suf = ":installment" if installment else ""
    kb = [
        [
            InlineKeyboardButton(text="база", callback_data=f"admin:give_sub:base:{user_id}{suf}"),
            InlineKeyboardButton(text="киты", callback_data=f"admin:give_sub:whales:{user_id}{suf}"),
        ],
        [InlineKeyboardButton(text="Назад", callback_data=f"admin:user:{user_id}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def give_sub_mouths_kb(sub_type: str, user_id: int | str, installment: bool = False) -> InlineKeyboardMarkup:
    suf = ":installment" if installment else ""
    kb = [
        [
            InlineKeyboardButton(text="1 месяц", callback_data=f"admin:give_sub:{sub_type}:30:{user_id}{suf}"),
            InlineKeyboardButton(text="3 месяца", callback_data=f"admin:give_sub:{sub_type}:90:{user_id}{suf}"),
        ],
        [
            InlineKeyboardButton(text="6 месяцев", callback_data=f"admin:give_sub:{sub_type}:180:{user_id}{suf}"),
            InlineKeyboardButton(text="12 месяцев", callback_data=f"admin:give_sub:{sub_type}:365:{user_id}{suf}"),
        ],
        [InlineKeyboardButton(text="Навсегда", callback_data=f"admin:give_sub:{sub_type}:None:{user_id}{suf}")],
        [InlineKeyboardButton(text="Свой период", callback_data=f"admin:give_sub:{sub_type}:self:{user_id}{suf}")],
        [InlineKeyboardButton(text="Обратно к пользователю", callback_data=f"admin:user:{user_id}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def give_sub_whales_base_kb() -> InlineKeyboardMarkup:
    kb = [[InlineKeyboardButton(text="КАБИНЕТ", callback_data="menu:access")]]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def mail_user_kb() -> InlineKeyboardMarkup:
    kb = [
        [
            InlineKeyboardButton(text="ПО ВСЕМ", callback_data="admin:mailing:all"),
            InlineKeyboardButton(text="ПО БАЗЕ", callback_data="admin:mailing:base"),
        ],
        [InlineKeyboardButton(text="ПО КЛУБУ КИТОВ", callback_data="admin:mailing:whales")],
        [InlineKeyboardButton(text="Ввести даты", callback_data="admin:mailing:dates")],
        [InlineKeyboardButton(text="ТЕСТ", callback_data="admin:mailing:test")],
        [InlineKeyboardButton(text="Назад", callback_data="admin:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)
