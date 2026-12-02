"""
Telegram-бот для подбора новостей в канал «Время госзакупок».

Каждые N минут (по умолчанию 15) проверяет RSS-ленты, оценивает
релевантность и присылает редактору подходящие новости.
"""

import asyncio
import logging
import os
import sys
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from dotenv import load_dotenv

from aiogram.client.session.aiohttp import AiohttpSession

from parser import fetch_all_rss, fetch_full_text, NewsItem
from scorer import score_news, make_hashed_id
from database import init_db, is_sent, mark_sent, get_setting, set_setting, cleanup_old
from duplicate_checker import check_duplicates

# ===== ЛОГИРОВАНИЕ =====
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

# ===== НАСТРОЙКИ =====
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
if not BOT_TOKEN:
    logger.critical("BOT_TOKEN не задан! Создайте .env на основе .env.example")
    sys.exit(1)

# Прокси — сначала из .env, потом из переменных окружения
PROXY_URL = os.getenv("PROXY_URL", "") or os.getenv("HTTPS_PROXY", "") or os.getenv("https_proxy", "") or os.getenv("HTTP_PROXY", "") or os.getenv("http_proxy", "")

# ===== ИНИЦИАЛИЗАЦИЯ =====
if PROXY_URL:
    # Убедимся, что URL начинается с протокола
    if not PROXY_URL.startswith(("http://", "https://", "socks5://", "socks4://")):
        PROXY_URL = "http://" + PROXY_URL
    logger.info("Используется прокси: %s", PROXY_URL)
    session = AiohttpSession(proxy=PROXY_URL)
    bot = Bot(token=BOT_TOKEN, session=session)
else:
    bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Хранилище ID редактора (в памяти + в БД)
_editor_id: int | None = None

# Хранилище ссылок на новости для кнопки «Полный текст»
# {hashed_id: (link, title, source_name)}
_news_links: dict[str, tuple[str, str, str]] = {}


# ===== КОМАНДЫ =====

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Приветствие и регистрация редактора."""
    global _editor_id
    _editor_id = message.from_user.id
    await set_setting("editor_chat_id", str(_editor_id))

    await message.answer(
        "👋 <b>Время госзакупок — Новостной бот</b>\n\n"
        "Я буду присылать вам новости, подобранные для канала.\n\n"
        "Команды:\n"
        "🔹 <code>/now</code> — проверить новости прямо сейчас\n"
        "🔹 <code>/interval N</code> — установить интервал проверки (в минутах)\n"
        "🔹 <code>/status</code> — текущие настройки\n"
        "🔹 <code>/skip</code> — пропустить следующую рассылку\n\n"
        "Первая подборка придёт через 15 минут (или измените интервал).",
        parse_mode="HTML"
    )
    logger.info("Редактор зарегистрирован: %s", _editor_id)


@dp.message(Command("now"))
async def cmd_now(message: types.Message):
    """Принудительная проверка новостей."""
    await message.answer("🔍 Проверяю источники...")
    await check_news(notify_empty=True)


@dp.message(Command("interval"))
async def cmd_interval(message: types.Message):
    """Установка интервала проверки."""
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("❌ Использование: /interval N (где N — минуты, от 1 до 120)")
        return
    minutes = int(parts[1])
    if minutes < 1 or minutes > 120:
        await message.answer("❌ Интервал должен быть от 1 до 120 минут")
        return
    await set_setting("interval_minutes", str(minutes))
    await message.answer(f"✅ Интервал проверки установлен: {minutes} мин.")


@dp.message(Command("status"))
async def cmd_status(message: types.Message):
    """Текущие настройки."""
    interval = await get_setting("interval_minutes", "15")
    min_score = await get_setting("min_score", "15")
    await message.answer(
        f"📊 <b>Текущие настройки</b>\n\n"
        f"⏱ Интервал проверки: <b>{interval} мин.</b>\n"
        f"🎯 Минимальный балл: <b>{min_score}</b>\n"
        f"📡 Источников RSS: <b>подключено</b>\n\n"
        f"<i>Изменить интервал: /interval N</i>",
        parse_mode="HTML"
    )


@dp.message(Command("skip"))
async def cmd_skip(message: types.Message):
    """Пропустить ближайшую рассылку."""
    await set_setting("skip_next", "1")
    await message.answer("⏭ Следующая плановая рассылка пропущена.")


# ===== ОБРАБОТКА КНОПОК =====

@dp.callback_query(lambda c: c.data.startswith("action_"))
async def handle_callback(callback: types.CallbackQuery):
    """Обработка нажатий на кнопки новости."""
    action, hashed_id = callback.data.split("_", 2)[1:]
    user_id = callback.from_user.id

    if action == "take":
        await callback.answer("✅ Отмечено как «взято в канал»", show_alert=False)
        logger.info("Новость %s взята в канал редактором %s", hashed_id, user_id)
    elif action == "skip":
        await callback.answer("⏭ Пропущено", show_alert=False)
        logger.info("Новость %s пропущена редактором %s", hashed_id, user_id)
    elif action == "text":
        # Показываем полный текст новости
        await callback.answer("📖 Загружаю полный текст...")
        news_data = _news_links.get(hashed_id)
        if not news_data:
            await callback.message.answer("❌ Ссылка на новость устарела. Попробуйте обновить подборку (/now).")
            return
        link, title, source_name = news_data
        full_text = await fetch_full_text(link)
        if full_text:
            msg = (
                f"<b>{title}</b>\n"
                f"📰 <i>{source_name}</i>\n\n"
                f"{full_text}\n\n"
                f"<a href=\"{link}\">🔗 Оригинал</a>"
            )
            await callback.message.answer(msg, parse_mode="HTML", disable_web_page_preview=True)
        else:
            await callback.message.answer(
                f"❌ Не удалось загрузить полный текст.\n"
                f"<a href=\"{link}\">🔗 Открыть оригинал</a>",
                parse_mode="HTML"
            )
    else:
        await callback.answer()


# ===== ОСНОВНАЯ ЛОГИКА ПРОВЕРКИ НОВОСТЕЙ =====

async def check_news(notify_empty: bool = False):
    """Проверяет RSS, оценивает новости и отправляет редактору."""
    global _editor_id

    if _editor_id is None:
        editor_str = await get_setting("editor_chat_id", "")
        if editor_str:
            _editor_id = int(editor_str)
        else:
            logger.warning("Редактор не зарегистрирован")
            return

    min_score = int(await get_setting("min_score", "15"))

    # Загружаем новости
    all_news = await fetch_all_rss()

    # Оцениваем и фильтруем (предварительная оценка без проверки дубликатов)
    candidates = []
    for item in all_news:
        score, verdict, reason = score_news(
            item.title, item.summary, item.source_name, item.category
        )
        if verdict == "skip":
            continue
        if score < min_score:
            continue

        hashed_id = make_hashed_id(item.link)
        if await is_sent(hashed_id):
            continue

        candidates.append((item, score, verdict, reason, hashed_id))

    if not candidates:
        if notify_empty:
            await bot.send_message(_editor_id, "🌫 Свежих подходящих новостей не найдено.")
        logger.info("Нет новых подходящих новостей")
        return

    # Сортируем по баллам (самые релевантные — первыми)
    candidates.sort(key=lambda x: x[1], reverse=True)

    # Проверяем дубликаты в Telegram (только для топ-10, чтобы не превысить лимиты)
    logger.info("Проверка дубликатов в Telegram-каналах для %d новостей...", min(10, len(candidates)))
    for i, (item, score, verdict, reason, hashed_id) in enumerate(candidates[:10]):
        found_in, penalty = await check_duplicates(item.title, item.summary)
        # Пересчитываем рейтинг с учётом эксклюзивности
        new_score, new_verdict, new_reason = score_news(
            item.title, item.summary, item.source_name, item.category,
            duplicate_penalty=penalty, found_in_channels=found_in
        )
        candidates[i] = (item, new_score, new_verdict, new_reason, hashed_id, found_in)

    # Пересортируем с учётом штрафов за дубликаты
    candidates.sort(key=lambda x: x[1], reverse=True)

    # Отправляем каждую новость отдельно
    sent_count = 0
    for item_data in candidates:
        if len(item_data) == 6:
            item, score, verdict, reason, hashed_id, found_in = item_data
        else:
            item, score, verdict, reason, hashed_id = item_data
            found_in = []

        if verdict == "skip":
            continue

        await send_news_to_editor(item, score, verdict, reason, hashed_id, found_in)
        sent_count += 1
        # Небольшая пауза между сообщениями, чтобы не флудить
        await asyncio.sleep(0.5)

    logger.info("Отправлено редактору %s новостей", sent_count)


async def send_news_to_editor(item: NewsItem, score: int, verdict: str,
                              reason: str, hashed_id: str,
                              found_in_channels: list = None):
    """Форматирует и отправляет одну новость редактору."""
    if found_in_channels is None:
        found_in_channels = []

    # Выбираем эмодзи и метку
    if verdict == "take":
        label = "✅ РЕКОМЕНДОВАНО"
    else:
        label = "⚠️ К РАССМОТРЕНИЮ"

    # Звёзды рейтинга
    stars = min(5, max(1, score // 20))
    stars_str = "⭐" * stars

    # Форматируем дату
    pub_date = item.published.strftime("%d.%m.%Y %H:%M") if item.published else "неизвестно"

    # Категория
    cat_map = {
        "federal": "🏛 Федеральная",
        "regional": "📍 Региональная",
        "international": "🌍 Международная",
        "industry": "🏭 Отраслевая",
    }
    cat_str = cat_map.get(item.category, item.category)

    # Строка о распространённости в Telegram
    if found_in_channels:
        # Показываем только первые 5 каналов
        shown = found_in_channels[:5]
        channels_str = ", ".join(f"@{ch}" for ch in shown)
        if len(found_in_channels) > 5:
            channels_str += f" и ещё {len(found_in_channels) - 5}"
        duplicate_line = f"\n\n📢 <b>Уже вышло в Telegram:</b> {channels_str}"
        if len(found_in_channels) >= 3:
            duplicate_line += "\n⚠️ <i>Новость широко растиражирована, эксклюзивность низкая</i>"
    else:
        duplicate_line = "\n\n🔒 <b>Эксклюзивная новость</b> — не найдена в других Telegram-каналах"

    text = (
        f"<b>{item.title}</b>\n\n"
        f"📰 <i>{item.source_name}</i>\n"
        f"📅 {pub_date} | {cat_str}\n\n"
        f"{item.summary[:500]}{'…' if len(item.summary) > 500 else ''}"
        f"{duplicate_line}\n\n"
        f"🔗 <a href=\"{item.link}\">{item.link}</a>\n"
        f"{stars_str} <b>Рейтинг: {score}</b> | {label}"
    )

    # Сохраняем ссылку для кнопки «Полный текст»
    _news_links[hashed_id] = (item.link, item.title, item.source_name)

    # Кнопки
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Взять в канал", callback_data=f"action_take_{hashed_id}")
    kb.button(text="⏭ Пропустить", callback_data=f"action_skip_{hashed_id}")
    kb.button(text="📖 Полный текст", callback_data=f"action_text_{hashed_id}")
    kb.adjust(2, 1)

    try:
        await bot.send_message(
            _editor_id,
            text,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=kb.as_markup(),
        )
        # Помечаем как отправленное
        await mark_sent(hashed_id, item.link, item.title)
    except Exception as e:
        logger.error("Ошибка отправки новости %s: %s", hashed_id, e)


# ===== ПЛАНОВАЯ ПРОВЕРКА =====

async def scheduled_check():
    """Запускает проверку новостей по расписанию."""
    while True:
        interval = int(await get_setting("interval_minutes", "15"))
        skip = await get_setting("skip_next", "0")

        if skip == "1":
            logger.info("Плановая рассылка пропущена по /skip")
            await set_setting("skip_next", "0")
        else:
            logger.info("Плановая проверка новостей (интервал: %s мин.)", interval)
            await check_news(notify_empty=False)

        # Очистка БГ раз в сутки
        await cleanup_old(days=7)

        await asyncio.sleep(interval * 60)


# ===== ЗАПУСК =====

async def main():
    """Точка входа."""
    await init_db()

    # Запускаем планировщик в фоне
    asyncio.create_task(scheduled_check())

    # Запускаем поллинг
    logger.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")
    except Exception as e:
        logger.critical("Критическая ошибка: %s", e)
        sys.exit(1)