"""
Обработка callback от инлайн-кнопок меню. Шаблон: все кнопки ведут к соответствующим текстам.
"""
from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.config import settings
from app.database import UserRepository, PaymentRepository
from app.services import verify_trc20_usdt
import app.texts as texts
import app.keyboards as kb

router = Router(name="menu_callback")

EXCHANGES_LIST = ["bybit", "okx", "bingx", "mexc", "bitget"]


class PaymentStates(StatesGroup):
    waiting_tx_hash = State()


async def _safe_edit_text(message: Message, text: str, reply_markup=None) -> None:
    """Редактирует сообщение; игнорирует ошибку «message is not modified»."""
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in (e.message or ""):
            raise


async def _user_discount(user_id: int) -> int:
    repo = UserRepository()
    user = await repo.get_by_telegram_id(user_id)
    return (user or {}).get("discount", 0)


def _payment_period_info(name: str, period_key: str, discount: int) -> tuple[str, int | float, str]:
    """
    Возвращает (product_name, price_with_discount, future_text) для текста «Информация о покупке».
    """
    now = datetime.now()
    if name == "base":
        base_prices = {
            "month": (30, 39),
            "3months": (90, 99),
            "six_months": (180, 179),
            "one_year": (365, 349),
            "full_access": (None, 999),
        }
    else:  # whales
        base_prices = {
            "3months": (90, 299),
            "six_months": (180, 499),
            "one_year": (365, 999),
            "full_access": (None, 2999),
        }

    days, base_price = base_prices.get(period_key, (30, 39 if name == "base" else 299))
    price = int(base_price * (1 - (discount / 100))) if discount else base_price

    if days is None:
        future_text = "📆 Подписка <b>Навсегда</b>"
    else:
        future_date = (now + timedelta(days=days)).strftime("%d.%m.%Y %H:%M:%S")
        future_text = f"📆 Подписка до: <b>{future_date}</b>"

    product_name = f"{'База' if name == 'base' else 'Клуб Китов'} {period_key}"
    return product_name, price, future_text


@router.callback_query(F.data == "menu:")
async def menu_root(cq: CallbackQuery) -> None:
    await cq.answer()
    text = texts.get_main_text(user_name=cq.from_user.username or cq.from_user.first_name or "друг")
    await _safe_edit_text(cq.message, text, reply_markup=kb.main_kb())


@router.callback_query(F.data == "menu:base")
async def menu_base(cq: CallbackQuery) -> None:
    await cq.answer()
    discount = await _user_discount(cq.from_user.id)
    await _safe_edit_text(cq.message, texts.get_base_text(discount), reply_markup=kb.period_base_kb())


@router.callback_query(F.data == "menu:whales")
async def menu_whales(cq: CallbackQuery) -> None:
    await cq.answer()
    discount = await _user_discount(cq.from_user.id)
    await _safe_edit_text(cq.message, texts.get_whales_text(discount), reply_markup=kb.period_whales_kb())


@router.callback_query(F.data == "menu:contacts")
async def menu_contacts(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message, texts.get_contacts_text(), reply_markup=kb.main_kb())


@router.callback_query(F.data == "menu:free_access")
async def menu_free_access(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(
        cq.message,
        texts.get_ref_text(),
        reply_markup=kb.free_access_kb(EXCHANGES_LIST),
    )


@router.callback_query(F.data.startswith("menu:add:"))
async def menu_add_exchange(cq: CallbackQuery) -> None:
    await cq.answer()
    exchange = (cq.data or "").replace("menu:add:", "").strip().lower()
    texts_map = {
        "bybit": texts.get_bybit_text(),
        "okx": texts.get_okx_text(),
        "bingx": texts.get_bingx_text(),
        "mexc": texts.get_mexc_text(),
        "bitget": texts.get_bitget_text(),
    }
    text = texts_map.get(exchange, texts.get_ref_text())
    await _safe_edit_text(cq.message, text, reply_markup=kb.free_access_kb(EXCHANGES_LIST))


@router.callback_query(F.data == "menu:access")
async def menu_access(cq: CallbackQuery) -> None:
    await cq.answer()
    # Шаблон: пока без подписок показываем "ничего не куплено"
    repo = UserRepository()
    user = await repo.get_by_telegram_id(cq.from_user.id)
    # TODO: когда появятся подписки — проверять их и показывать кабинет
    has_subs = False  # пока всегда нет
    if has_subs and user:
        name = cq.from_user.username or cq.from_user.first_name or "друг"
        discount = user.get("discount", 0)
        text = texts.get_my_access_text(user_name=name, text="", discount=discount)
        await _safe_edit_text(cq.message, text, reply_markup=kb.cabinet_kb())
    else:
        await _safe_edit_text(cq.message, texts.get_nothing_text(), reply_markup=kb.nothing_kb())


@router.callback_query(F.data == "mememe")
async def menu_cabinet_base(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message,
        "Тут собраны все официальные ссылки на каналы Базы.",
        reply_markup=kb.access_base_menu_base_kb(),
    )


@router.callback_query(F.data == "menu:access:channels")
async def menu_access_channels(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message, texts.get_clubs_text(), reply_markup=kb.cabinet_kb())


@router.callback_query(F.data == "menu:access:courses")
async def menu_access_courses(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message, texts.get_courses_text(), reply_markup=kb.cabinet_kb())


@router.callback_query(F.data == "menu:access:courses:all")
async def menu_access_courses_all(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message, texts.get_courses_text(), reply_markup=kb.cabinet_kb())


@router.callback_query(F.data == "menu:access:copytrade")
async def menu_access_copytrade(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(
        cq.message,
        texts.get_copytrade_text(),
        reply_markup=kb.whales_menu_copytrade_kb(),
    )


@router.callback_query(F.data.startswith("menu:buy:base:"))
async def menu_buy_base(cq: CallbackQuery, state: FSMContext) -> None:
    await cq.answer()
    user_id = cq.from_user.id
    discount = await _user_discount(user_id)
    data = (cq.data or "").split(":")
    period_key = data[3] if len(data) > 3 else "month"
    product_name, price, future_text = _payment_period_info("base", period_key, discount)

    payment_repo = PaymentRepository()
    invoice = await payment_repo.create_invoice(
        telegram_id=user_id,
        product_name=product_name,
        product_code="base",
        period_key=period_key,
        amount_usdt=price,
        future_text=future_text,
    )

    text = texts.get_payment_info_text(product_name, price, future_text)
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Назад", callback_data="menu:base")]]
    )
    await _safe_edit_text(cq.message, text, reply_markup=keyboard)

    await state.set_state(PaymentStates.waiting_tx_hash)
    await state.update_data(invoice_id=str(invoice["_id"]))


@router.callback_query(F.data.startswith("menu:buy:whales:"))
async def menu_buy_whales(cq: CallbackQuery, state: FSMContext) -> None:
    await cq.answer()
    user_id = cq.from_user.id
    discount = await _user_discount(user_id)
    data = (cq.data or "").split(":")
    period_key = data[3] if len(data) > 3 else "3months"
    product_name, price, future_text = _payment_period_info("whales", period_key, discount)

    payment_repo = PaymentRepository()
    invoice = await payment_repo.create_invoice(
        telegram_id=user_id,
        product_name=product_name,
        product_code="whales",
        period_key=period_key,
        amount_usdt=price,
        future_text=future_text,
    )

    text = texts.get_payment_info_text(product_name, price, future_text)
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Назад", callback_data="menu:whales")]]
    )
    await _safe_edit_text(cq.message, text, reply_markup=keyboard)

    await state.set_state(PaymentStates.waiting_tx_hash)
    await state.update_data(invoice_id=str(invoice["_id"]))


@router.callback_query(F.data == "menu:lk:base")
async def menu_lk_base(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message,
        "Тут собраны все официальные ссылки на каналы Базы.",
        reply_markup=kb.access_base_menu_base_kb(),
    )


@router.callback_query(F.data == "menu:lk:whales")
async def menu_lk_whales(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message,
        "Тут собраны все официальные ссылки на каналы Клуба Китов.",
        reply_markup=kb.access_base_menu_whales_kb(),
    )


@router.callback_query(F.data.startswith("admin:"))
async def admin_placeholder(cq: CallbackQuery) -> None:
    await cq.answer()
    await _safe_edit_text(cq.message,
        "🅰️ Админ-панель (шаблон). Функционал будет добавлен позже.",
        reply_markup=kb.main_kb(),
    )


@router.callback_query()
async def menu_fallback(cq: CallbackQuery) -> None:
    """Устаревшая или неизвестная кнопка."""
    await cq.answer()
    await _safe_edit_text(
        cq.message,
        "Привет! Вы нажали на устаревшую кнопку. Нажмите /start чтобы обновить меню.",
    )


@router.message(PaymentStates.waiting_tx_hash)
async def handle_tx_hash(message: Message, state: FSMContext) -> None:
    tx_hash = (message.text or "").strip()
    if not tx_hash or len(tx_hash) < 10:
        await message.answer(
            "Хэш транзакции выглядит некорректно.\n"
            "Отправь, пожалуйста, полный хэш одним сообщением."
        )
        return

    await state.clear()

    payment_repo = PaymentRepository()
    existing = await payment_repo.find_by_tx_hash(tx_hash)
    if existing:
        await message.answer(
            "Этот хэш транзакции уже был использован для другого платежа.\n"
            "Если ты оплатил новый заказ — пришли хэш именно этой транзакции."
        )
        return

    invoice = await payment_repo.get_last_waiting_for_user(message.from_user.id)
    if not invoice:
        await message.answer(
            "У тебя нет ожидающих оплат.\n"
            "Если это ошибка — нажми /start и попробуй оформить подписку заново."
        )
        return

    ok, err = await verify_trc20_usdt(
        tx_hash=tx_hash,
        to_address=settings.RECIPIENT_USDT_TRC20,
        min_amount_usdt=float(invoice["amount_usdt"]),
    )
    if not ok:
        await message.answer(
            f"❌ Проверка транзакции не прошла.\n\n{err}\n\n"
            "Пришли правильный хэш или напиши @glavsot, если оплата уже прошла."
        )
        return

    await payment_repo.mark_paid(invoice_id=invoice["_id"], tx_hash=tx_hash)

    await message.answer(
        "✅ Оплата подтверждена по блокчейну.\n"
        "Подписка будет активирована в ближайшее время. По вопросам — @glavsot."
    )
