# Marketbot — шаблон (чистая версия)

Новый бот с той же логикой и текстами/кнопками, что и старый, но с нормальной структурой и **MongoDB** вместо MySQL.

## Структура

- **config** — настройки (BOT_TOKEN, MONGODB_URI из .env)
- **database** — MongoDB: подключение, модель пользователя, репозиторий (upsert при /start)
- **texts** — все текстовые сообщения
- **keyboards** — все инлайн-клавиатуры
- **bot** — экземпляр Bot и Dispatcher (aiogram 3)
- **handlers** — /start (регистрация в БД) и обработка callback меню (шаблон)

## Запуск

1. Установить зависимости:
   ```bash
   pip install -r app/requirements.txt
   ```

2. Скопировать `.env.example` в `.env` и указать `BOT_TOKEN` (и при необходимости `MONGODB_URI`, `MONGODB_DB_NAME`).

3. Запустить локальную MongoDB (например, `mongod` или Docker).

4. Запустить бота:
   ```bash
   python -m app.main
   ```
   Из корня репозитория:
   ```bash
   cd d:\Bots\marketbot_glavbot
   python -m app.main
   ```

## Поведение

- **При /start** пользователь создаётся или обновляется в MongoDB (telegram_id, username, first_name, last_name, language_code, is_premium, date_joined, last_active_at, discount и др.).
- Все кнопки меню работают: открываются соответствующие тексты и клавиатуры (БАЗА, КЛУБ КИТОВ, Контакты, Бесплатный доступ, биржи, личный кабинет и т.д.).
- Админ-кнопки пока заглушка («Админ-панель (шаблон)»).

Дальше буду добавлять: подписки, оплату, админку, каналы и т.д.
