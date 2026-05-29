from datetime import datetime, timedelta, timezone
import logging

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.models.angle import Angle
from app.models.feedback import Feedback
from app.models.geo import Geo
from app.models.headline import Headline
from app.models.info_reason import InfoReason
from app.models.report import Report
from app.models.risk import RiskAssessment
from app.models.source import Source
from app.schemas.report import PipelineRunResponse, RunAllItem
from app.services.llm_service import BaseLLMProvider, get_llm_provider
from app.services.news_collector import CollectedNewsItem, MockCollector, get_collector
from app.services.report_service import build_markdown_report
from app.services.telegram_service import send_report
from app.utils.dates import ensure_utc
from app.utils.text import normalize_text

logger = logging.getLogger(__name__)


class PipelineService:
    def __init__(self, session: AsyncSession, llm_provider: BaseLLMProvider | None = None) -> None:
        self.session = session
        self.llm = llm_provider or get_llm_provider()
        self.settings = get_settings()

    async def run_for_geo(self, geo_id: int, notify_telegram: bool = True) -> PipelineRunResponse:
        geo = await self.session.get(Geo, geo_id)
        if not geo:
            raise HTTPException(status_code=404, detail="Geo not found")

        sources = await self._get_active_sources(geo_id)
        collected_items = await self._collect_items(geo_id, sources)
        if not collected_items:
            collected_items = await MockCollector(url_namespace=f"geo-{geo_id}").collect()
        collected_items = collected_items[:20]

        info_reasons: list[InfoReason] = []
        for item in collected_items:
            existing = await self._find_existing_info_reason(geo_id, item)
            if existing:
                continue
            classification = await self.llm.classify_info_reason(item)
            source = self._source_for_item(sources, item)
            reason = InfoReason(
                geo_id=geo_id,
                source=source,
                title=item.title,
                normalized_title=normalize_text(item.title),
                source_url=item.url,
                published_at=ensure_utc(item.published_at),
                category=classification.category,
                short_description=classification.short_description,
                emotional_trigger=classification.emotional_trigger,
                relevance_period=classification.relevance_period,
                raw_content=item.raw_content,
                reliability_score=classification.reliability_score,
            )
            self.session.add(reason)
            try:
                await self.session.flush()
            except IntegrityError:
                await self.session.rollback()
                continue
            info_reasons.append(reason)

        angles: list[Angle] = []
        headlines_count = 0
        for reason in info_reasons:
            angle_results = await self.llm.generate_angles(reason.title, reason.short_description)
            for angle_result in angle_results[:3]:
                angle = Angle(
                    info_reason=reason,
                    angle_text=angle_result.angle_text,
                    offer_connection=angle_result.offer_connection,
                    audience_pain=angle_result.audience_pain,
                    creative_type=angle_result.creative_type,
                    testing_priority=angle_result.testing_priority,
                )
                self.session.add(angle)
                await self.session.flush()
                angle.generated_headlines = []
                for headline_result in (await self.llm.generate_headlines(angle.angle_text))[:3]:
                    headline = Headline(
                        angle=angle,
                        text=headline_result.text,
                        format=headline_result.format,
                        length_chars=len(headline_result.text),
                    )
                    self.session.add(headline)
                    angle.generated_headlines.append(headline)
                    headlines_count += 1
                angles.append(angle)

        top_angles = await self.llm.rank_ideas(angles)
        top_reason_ids = {angle.info_reason_id for angle in top_angles}
        for reason in info_reasons:
            if reason.id not in top_reason_ids:
                continue
            risk_result = await self.llm.assess_risks(reason.title, reason.category)
            risk = RiskAssessment(
                info_reason=reason,
                legal_risk=risk_result.legal_risk,
                platform_ban_risk=risk_result.platform_ban_risk,
                audience_negative_risk=risk_result.audience_negative_risk,
                reputation_risk=risk_result.reputation_risk,
                expiration_risk=risk_result.expiration_risk,
                risk_summary=risk_result.risk_summary,
            )
            reason.generated_risk = risk
            self.session.add(risk)

        await self.session.flush()
        generated_at = datetime.now(timezone.utc)
        period_end = generated_at
        period_start = min((ensure_utc(item.published_at) for item in collected_items if item.published_at), default=generated_at - timedelta(days=3))
        previous_report = await self._get_latest_report(geo_id)
        previous_feedback = await self._get_previous_feedback(previous_report.id if previous_report else None)
        markdown = await build_markdown_report(
            self.session,
            geo,
            info_reasons,
            angles,
            top_angles,
            generated_at,
            period_start,
            period_end,
            self.settings.responsible_lead,
            previous_report,
            previous_feedback,
        )
        report = Report(
            geo_id=geo_id,
            generated_at=generated_at,
            period_start=period_start,
            period_end=period_end,
            responsible_lead=self.settings.responsible_lead,
            previous_report_id=previous_report.id if previous_report else None,
            markdown_content=markdown,
        )
        self.session.add(report)
        await self.session.commit()
        await self.session.refresh(report)
        if notify_telegram:
            await send_report(report.markdown_content)
        return PipelineRunResponse(
            report_id=report.id,
            geo_id=geo_id,
            info_reasons_count=len(info_reasons),
            angles_count=len(angles),
            headlines_count=headlines_count,
            status="completed",
        )

    async def run_all(self, notify_telegram: bool = True) -> list[RunAllItem]:
        result = await self.session.execute(select(Geo).where(Geo.is_active.is_(True)).order_by(Geo.id))
        geos = list(result.scalars().all())
        items: list[RunAllItem] = []
        for geo in geos:
            try:
                response = await self.run_for_geo(geo.id, notify_telegram=notify_telegram)
                items.append(RunAllItem(geo_id=geo.id, status="completed", report_id=response.report_id))
            except Exception as exc:
                logger.exception("Pipeline failed for geo_id=%s", geo.id)
                await self.session.rollback()
                items.append(RunAllItem(geo_id=geo.id, status="failed", error=str(exc)))
        return items

    async def _get_active_sources(self, geo_id: int) -> list[Source]:
        result = await self.session.execute(
            select(Source).where(Source.geo_id == geo_id, Source.is_active.is_(True)).order_by(Source.id)
        )
        return list(result.scalars().all())

    async def _collect_items(self, geo_id: int, sources: list[Source]) -> list[CollectedNewsItem]:
        if not sources:
            return await MockCollector(url_namespace=f"geo-{geo_id}").collect()
        items: list[CollectedNewsItem] = []
        for source in sources:
            collector = get_collector(source.source_type)
            if not collector:
                continue
            try:
                items.extend(await collector.collect(source))
            except Exception:
                logger.exception("Source collection failed: source_id=%s", source.id)
        return items

    async def _find_existing_info_reason(self, geo_id: int, item: CollectedNewsItem) -> InfoReason | None:
        normalized_title = normalize_text(item.title)
        result = await self.session.execute(
            select(InfoReason).where(
                (InfoReason.source_url == item.url)
                | ((InfoReason.geo_id == geo_id) & (InfoReason.normalized_title == normalized_title))
            )
        )
        return result.scalar_one_or_none()

    def _source_for_item(self, sources: list[Source], item: CollectedNewsItem) -> Source | None:
        for source in sources:
            if item.url.startswith(source.url) or source.url in item.url:
                return source
        return sources[0] if sources else None

    async def _get_latest_report(self, geo_id: int) -> Report | None:
        result = await self.session.execute(
            select(Report).where(Report.geo_id == geo_id).order_by(Report.generated_at.desc(), Report.id.desc()).limit(1)
        )
        return result.scalar_one_or_none()

    async def _get_previous_feedback(self, previous_report_id: int | None) -> list[Feedback]:
        if not previous_report_id:
            return []
        result = await self.session.execute(select(Feedback).where(Feedback.report_id == previous_report_id))
        return list(result.scalars().all())
