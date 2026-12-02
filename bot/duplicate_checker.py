"""Модуль проверки дублирования новостей в Telegram-каналах.

Проверяет, выходила ли уже новость в известных Telegram-каналах.
Использует поиск по заголовку через публичный API Telegram (t.me/s/).

Внимание: это эвристический метод. Полнота зависит от доступности
каналов и совпадения заголовков.
"""

import asyncio
import logging
import re
from typing import List, Tuple, Set
from datetime import datetime, timezone, timedelta

import aiohttp
from bs4 import BeautifulSoup

from telegram_channels_data import TELEGRAM_CHANNELS, HIGH_PRIORITY_CHANNELS

logger = logging.getLogger(__name__)

# Сколько каналов проверять за один раз (чтобы не превысить лимиты Telegram)
MAX_CHECK_PER_CYCLE = 30
# Временное окно — ищем новости не старше N часов
LOOKBACK_HOURS = 48


async def check_duplicates(title: str, summary: str) -> Tuple[List[str], int]:
    """Проверяет, выходила ли новость в Telegram-каналах.

    Возвращает:
        - список username каналов, где найдена новость
        - штрафные баллы (чем больше каналов, тем ниже эксклюзивность)
    """
    # Берём ключевые слова из заголовка для поиска
    keywords = _extract_keywords(title, summary)

    if not keywords:
        return [], 0

    found_in = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }

    connector = aiohttp.TCPConnector(limit=5)

    # Проверяем только приоритетные каналы + случайную выборку из остальных
    channels_to_check = _select_channels()

    async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
        tasks = [
            _search_channel(session, username, keywords)
            for _, username, _, _ in channels_to_check
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    for (name, username, cat, desc), result in zip(channels_to_check, results):
        if isinstance(result, Exception):
            logger.debug("Ошибка при проверке канала %s: %s", username, result)
            continue
        if result:
            found_in.append(username)
            logger.info("Новость найдена в канале @%s (%s)", username, name)

    # Расчёт штрафа
    penalty = _calculate_penalty(found_in)

    return found_in, penalty


def _extract_keywords(title: str, summary: str, max_words: int = 5) -> str:
    """Извлекает ключевые слова из заголовка для поиска.

    Берёт первые max_words значимых слов из заголовка.
    """
    # Очищаем от спецсимволов
    clean = re.sub(r'[^\w\s]', ' ', title)
    words = clean.split()

    # Фильтруем короткие и стоп-слова
    stop_words = {"этот", "тот", "такой", "который", "чтобы", "также",
                  "уже", "ещё", "еще", "все", "они", "она", "оно",
                  "что", "как", "так", "из", "для", "над", "под",
                  "или", "но", "и", "а", "в", "на", "с", "по", "от",
                  "до", "о", "об", "при", "за", "не", "ни", "да",
                  "нет", "будет", "был", "была", "были", "стал",
                  "могут", "может", "после", "года", "году", "лет",
                  "россии", "рф", "россия"}

    significant = [w for w in words if w.lower() not in stop_words and len(w) > 2]

    if not significant:
        return ""

    # Берём первые 3-5 значимых слов
    query_words = significant[:max_words]
    return " ".join(query_words)


def _select_channels() -> List[tuple]:
    """Выбирает каналы для проверки: все приоритетные + случайные из остальных."""
    priority = []
    others = []

    for ch in TELEGRAM_CHANNELS:
        name, username, cat, desc = ch
        if username in HIGH_PRIORITY_CHANNELS:
            priority.append(ch)
        else:
            others.append(ch)

    # Берём все приоритетные + часть остальных
    import random
    random.shuffle(others)
    selected = priority + others[:max(0, MAX_CHECK_PER_CYCLE - len(priority))]

    return selected


async def _search_channel(session: aiohttp.ClientSession,
                          username: str, keywords: str) -> bool:
    """Ищет ключевые слова в одном Telegram-канале через t.me/s/."""
    url = f"https://t.me/s/{username}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return False
            html = await resp.text()

        # Ищем ключевые слова в HTML
        soup = BeautifulSoup(html, "lxml")
        text = soup.get_text(separator=" ", strip=True).lower()

        # Проверяем каждое слово из ключевых
        keyword_list = keywords.lower().split()
        # Для совпадения нужно, чтобы нашлось хотя бы 60% ключевых слов
        found_count = sum(1 for kw in keyword_list if kw in text)
        threshold = max(2, len(keyword_list) * 0.6)

        return found_count >= threshold

    except asyncio.TimeoutError:
        return False
    except Exception as e:
        logger.debug("Ошибка поиска в @%s: %s", username, e)
        return False


def _calculate_penalty(found_in: List[str]) -> int:
    """Рассчитывает штраф за дублирование.

    Чем больше каналов, тем меньше эксклюзивность.
    """
    if not found_in:
        return 0

    # Считаем, сколько из найденных — приоритетные
    priority_hits = sum(1 for ch in found_in if ch in HIGH_PRIORITY_CHANNELS)
    total_hits = len(found_in)

    # База: -10 баллов за каждый приоритетный канал, -5 за остальные
    penalty = priority_hits * 10 + (total_hits - priority_hits) * 5

    # Если новость в 3+ приоритетных каналах — она полностью неэксклюзивна
    if priority_hits >= 3:
        penalty += 30

    logger.debug("Штраф за дублирование: %d (найдено в %d каналах, из них %d приоритетных)",
                 penalty, total_hits, priority_hits)
    return penalty