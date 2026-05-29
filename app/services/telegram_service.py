import html
import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def split_message(text: str, limit: int = 3900) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in text.splitlines():
        if len(current) + len(line) + 1 > limit:
            chunks.append(current)
            current = ""
        current += line + "\n"
    if current:
        chunks.append(current)
    return chunks or [""]


async def send_report(report_markdown: str) -> None:
    settings = get_settings()
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        logger.info("Telegram is not configured, report delivery skipped")
        return
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    safe_text = html.escape(report_markdown)
    try:
        for chunk in split_message(safe_text):
            await bot.send_message(chat_id=settings.telegram_chat_id, text=f"<pre>{chunk}</pre>")
    except Exception:
        logger.exception("Failed to send Telegram report")
    finally:
        await bot.session.close()
