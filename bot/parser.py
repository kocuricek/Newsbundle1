"""Парсинг RSS-лент и HTML-страниц."""

import asyncio
import logging
import os
from datetime import datetime, timezone
from typing import List, Dict, Optional

import feedparser
import aiohttp
from bs4 import BeautifulSoup

from sources.rss_feeds import RSS_FEEDS, HTML_SOURCES

logger = logging.getLogger(__name__)


class NewsItem:
    """Структура новости."""

    def __init__(self, title: str, link: str, summary: str, published: datetime,
                 source_name: str, category: str, full_text: str = ""):
        self.title = title
        self.link = link
        self.summary = summary
        self.published = published
        self.source_name = source_name
        self.category = category
        self.full_text = full_text  # полный текст, загруженный по ссылке

    def __repr__(self):
        return f"<NewsItem {self.source_name}: {self.title[:50]}>"


async def fetch_full_text(url: str, timeout: int = 15) -> str:
    """Загружает полный текст новости по ссылке."""
    proxy_url = os.environ.get("HTTPS_PROXY", "") or os.environ.get("https_proxy", "") or os.environ.get("HTTP_PROXY", "") or os.environ.get("http_proxy", "")
    if proxy_url and not proxy_url.startswith(("http://", "https://", "socks5://", "socks4://")):
        proxy_url = "http://" + proxy_url

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        connector = aiohttp.TCPConnector(ssl=False)  # отключаем проверку SSL для проблемных сайтов
        async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
            kwargs = {"timeout": aiohttp.ClientTimeout(total=timeout)}
            if proxy_url:
                kwargs["proxy"] = proxy_url
            async with session.get(url, **kwargs) as resp:
                if resp.status != 200:
                    return ""
                html = await resp.text()
    except Exception as e:
        logger.debug("Ошибка загрузки полного текста %s: %s", url, e)
        return ""

    # Парсим HTML — пытаемся найти основной текст
    soup = BeautifulSoup(html, "lxml")

    # Удаляем ненужные элементы
    for tag in soup.find_all(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()

    # Пробуем разные селекторы для основного контента
    article = None
    for selector in ["article", "[itemprop='articleBody']", ".article__text", ".news__text",
                     ".post__text", ".content__text", "main", ".material-content",
                     ".entry-content", ".node-content", ".field-name-body"]:
        article = soup.select_one(selector)
        if article:
            break

    if not article:
        # Если не нашли — берём весь body
        article = soup.find("body")

    if not article:
        return ""

    text = article.get_text(separator="\n", strip=True)
    # Чистим от лишних пробелов
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    text = "\n".join(lines)

    # Ограничиваем длину (Telegram — 4096 символов на сообщение)
    return text[:3500]


async def fetch_rss(session: aiohttp.ClientSession,
                    source_name: str, url: str, category: str,
                    timeout: int = 15) -> List[NewsItem]:
    """Парсит одну RSS-ленту."""
    items = []
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
            if resp.status != 200:
                logger.warning("RSS %s (%s) вернул %s", source_name, url, resp.status)
                return []
            xml_data = await resp.read()

        loop = asyncio.get_event_loop()
        feed = await loop.run_in_executor(None, feedparser.parse, xml_data)

        for entry in feed.entries[:15]:  # берём максимум 15 свежих записей
            title = entry.get("title", "").strip()
            link = entry.get("link", "").strip()
            summary = entry.get("summary", entry.get("description", "")).strip()
            # Очистка HTML из summary
            summary = BeautifulSoup(summary, "lxml").get_text(separator=" ", strip=True)

            # Парсим дату
            published = _parse_date(entry)

            if title and link:
                items.append(NewsItem(
                    title=title,
                    link=link,
                    summary=summary[:1000],  # ограничим длину
                    published=published,
                    source_name=source_name,
                    category=category,
                ))
    except asyncio.TimeoutError:
        logger.warning("Таймаут RSS: %s (%s)", source_name, url)
    except Exception as e:
        logger.error("Ошибка парсинга RSS %s: %s", source_name, e)

    return items


async def fetch_all_rss() -> List[NewsItem]:
    """Парсит все RSS-ленты параллельно."""
    connector = aiohttp.TCPConnector(limit=20)  # не более 20 одновременных соединений
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }
    # Прокси из переменных окружения
    proxy_url = os.environ.get("HTTPS_PROXY", "") or os.environ.get("https_proxy", "") or os.environ.get("HTTP_PROXY", "") or os.environ.get("http_proxy", "")
    if proxy_url and not proxy_url.startswith(("http://", "https://", "socks5://", "socks4://")):
        proxy_url = "http://" + proxy_url
    async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
        tasks = [
            fetch_rss(session, name, url, cat)
            for name, url, cat in RSS_FEEDS
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    # Собираем все новости в один список
    all_items = []
    for items in results:
        if isinstance(items, Exception):
            logger.error("Ошибка в одной из задач парсинга: %s", items)
            continue
        all_items.extend(items)

    # Сортируем по дате (свежие сверху)
    all_items.sort(key=lambda x: x.published, reverse=True)
    logger.info("Загружено %s новостей из RSS", len(all_items))
    return all_items


def _parse_date(entry) -> datetime:
    """Парсит дату из RSS-записи."""
    # Пробуем разные поля
    for field in ("published_parsed", "updated_parsed"):
        parsed = entry.get(field)
        if parsed:
            try:
                import time
                return datetime.fromtimestamp(time.mktime(parsed), tz=timezone.utc)
            except Exception:
                pass

    # Пробуем строковое представление
    for field in ("published", "updated"):
        date_str = entry.get(field)
        if date_str:
            try:
                from dateutil import parser as dateparser
                return dateparser.parse(date_str).replace(tzinfo=timezone.utc)
            except ImportError:
                # dateutil нет — пробуем встроенные форматы
                from email.utils import parsedate_to_datetime
                try:
                    return parsedate_to_datetime(date_str)
                except Exception:
                    pass
            except Exception:
                pass

    return datetime.now(timezone.utc)