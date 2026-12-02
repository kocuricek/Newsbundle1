"""Работа с SQLite — хранение отправленных новостей и настроек."""

import aiosqlite
import logging
from datetime import datetime, timezone
from typing import Set, Optional

logger = logging.getLogger(__name__)

DB_PATH = "bot.db"


async def init_db():
    """Создаёт таблицы при первом запуске."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sent_news (
                hashed_id TEXT PRIMARY KEY,
                link TEXT NOT NULL,
                title TEXT NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        # По умолчанию интервал — 15 минут
        await db.execute("""
            INSERT OR IGNORE INTO settings (key, value)
            VALUES ('interval_minutes', '15')
        """)
        await db.execute("""
            INSERT OR IGNORE INTO settings (key, value)
            VALUES ('min_score', '15')
        """)
        await db.commit()
    logger.info("База данных инициализирована")


async def is_sent(hashed_id: str) -> bool:
    """Проверяет, отправляли ли уже эту новость."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT 1 FROM sent_news WHERE hashed_id = ?", (hashed_id,)
        )
        return await cursor.fetchone() is not None


async def mark_sent(hashed_id: str, link: str, title: str):
    """Помечает новость как отправленную."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO sent_news (hashed_id, link, title) VALUES (?, ?, ?)",
            (hashed_id, link, title)
        )
        await db.commit()


async def get_setting(key: str, default: str = "") -> str:
    """Получает настройку."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        row = await cursor.fetchone()
        return row[0] if row else default


async def set_setting(key: str, value: str):
    """Устанавливает настройку."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        await db.commit()


async def cleanup_old(days: int = 7):
    """Удаляет записи старше N дней."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM sent_news WHERE sent_at < datetime('now', ?)",
            (f"-{days} days",)
        )
        await db.commit()
    logger.info("Очистка БД: удалены записи старше %s дней", days)