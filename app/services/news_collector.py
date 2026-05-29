from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import logging

import feedparser
import httpx

from app.models.enums import SourceType
from app.models.source import Source
from app.utils.dates import ensure_utc

logger = logging.getLogger(__name__)


@dataclass
class CollectedNewsItem:
    title: str
    url: str
    published_at: datetime | None
    summary: str
    raw_content: str


class BaseSourceCollector:
    async def collect(self, source: Source) -> list[CollectedNewsItem]:
        raise NotImplementedError


class RSSCollector(BaseSourceCollector):
    async def collect(self, source: Source) -> list[CollectedNewsItem]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(source.url)
            response.raise_for_status()
        parsed = feedparser.parse(response.content)
        items: list[CollectedNewsItem] = []
        for entry in parsed.entries[:20]:
            published = None
            if getattr(entry, "published_parsed", None):
                published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            items.append(
                CollectedNewsItem(
                    title=getattr(entry, "title", "Без заголовка"),
                    url=getattr(entry, "link", source.url),
                    published_at=published,
                    summary=summary,
                    raw_content=str(dict(entry)),
                )
            )
        return items


class MockCollector(BaseSourceCollector):
    def __init__(self, url_namespace: str = "default") -> None:
        self.url_namespace = url_namespace

    async def collect(self, source: Source | None = None) -> list[CollectedNewsItem]:
        now = datetime.now(timezone.utc)
        topics = [
            "Рост цен на продукты снова стал главной темой недели",
            "Новый налоговый закон обсуждают предприниматели и семьи",
            "Банки ужесточают требования к клиентам после серии жалоб",
            "Популярный артист оказался в центре громкого скандала",
            "В соцсетях вирусится история о внезапной экономии на подписках",
            "Горожане спорят из-за повышения тарифов на транспорт",
            "Эксперты предупреждают о новой волне финансовых мошенничеств",
            "Молодые семьи активно обсуждают падение реальных доходов",
            "Локальные медиа пишут о дефиците рабочих мест в регионе",
            "Видео с необычной покупательской привычкой набрало миллионы просмотров",
            "Общественная дискуссия о доверии к крупным сервисам усилилась",
            "Пользователи жалуются на скрытые комиссии и сложные условия",
        ]
        return [
            CollectedNewsItem(
                title=title,
                url=f"https://mock.local/{self.url_namespace}/news/{index}",
                published_at=ensure_utc(now - timedelta(hours=index * 5)),
                summary=f"Короткое описание: {title.lower()}. Тема активно обсуждается в локальных каналах.",
                raw_content=f"{title}. Подробности, реакции аудитории и локальный контекст.",
            )
            for index, title in enumerate(topics, start=1)
        ]


def get_collector(source_type: SourceType) -> BaseSourceCollector | None:
    if source_type in {SourceType.rss, SourceType.top_media, SourceType.local_media, SourceType.tabloid}:
        return RSSCollector()
    logger.warning("Unsupported source type skipped: %s", source_type)
    return None
