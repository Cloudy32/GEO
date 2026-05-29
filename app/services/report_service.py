from collections import defaultdict
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.angle import Angle
from app.models.feedback import Feedback
from app.models.geo import Geo
from app.models.info_reason import InfoReason
from app.models.report import Report
from app.utils.dates import format_human_date


def _cell(value: object) -> str:
    return str(value or "").replace("\n", " ").replace("|", "\\|")


async def build_markdown_report(
    session: AsyncSession,
    geo: Geo,
    info_reasons: list[InfoReason],
    angles: list[Angle],
    top_angles: list[Angle],
    generated_at: datetime,
    period_start: datetime,
    period_end: datetime,
    responsible_lead: str,
    previous_report: Report | None,
    previous_feedback: list[Feedback],
) -> str:
    lines: list[str] = [
        f"# AI-мониторинг инфоповодов: {geo.name}",
        "",
        "## 1. Шапка",
        f"- GEO: {geo.name} ({geo.country_code})",
        f"- Дата генерации: {format_human_date(generated_at)}",
        f"- Период покрытия новостей: {format_human_date(period_start)} — {format_human_date(period_end)}",
        f"- Ответственный тимлид: {responsible_lead}",
        f"- Предыдущий выпуск: {previous_report.id if previous_report else 'нет'}",
        "",
        "## 2. Сырые инфоповоды",
        "| # | Заголовок | Источник | Тип источника | Дата | Категория | Описание | Триггер | Актуальность |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for index, reason in enumerate(info_reasons[:20], start=1):
        source_name = reason.source.name if reason.source else "MockCollector"
        source_type = reason.source.source_type.value if reason.source else "mock"
        lines.append(
            f"| {index} | {_cell(reason.title)} | {_cell(source_name)} | {_cell(source_type)} | "
            f"{format_human_date(reason.published_at)} | {reason.category.value} | {_cell(reason.short_description)} | "
            f"{reason.emotional_trigger.value} | {reason.relevance_period.value} |"
        )

    lines.extend(
        [
            "",
            "## 3. Углы и идеи",
            "| # | Инфоповод | Угол | Связка с оффером | Боль аудитории | Тип креатива | Приоритет |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for index, angle in enumerate(angles[:30], start=1):
        lines.append(
            f"| {index} | {_cell(angle.info_reason.title)} | {_cell(angle.angle_text)} | "
            f"{_cell(angle.offer_connection)} | {_cell(angle.audience_pain)} | "
            f"{angle.creative_type.value} | {angle.testing_priority.value} |"
        )

    lines.extend(["", "## 4. Заголовки"])
    grouped: dict[int, list[str]] = defaultdict(list)
    for angle in angles:
        headlines = getattr(angle, "generated_headlines", None)
        if headlines is None:
            headlines = angle.headlines
        for headline in headlines:
            grouped[angle.id].append(
                f"| {_cell(headline.text)} | {_cell(angle.angle_text)} | {headline.format.value} | {headline.length_chars} |"
            )
    total = 0
    for angle in angles[:20]:
        if total >= 50:
            break
        lines.extend(
            [
                "",
                f"### Идея {angle.id}: {angle.angle_text}",
                "| Заголовок | Идея-родитель | Формат | Длина |",
                "|---|---|---|---|",
            ]
        )
        for row in grouped.get(angle.id, [])[:3]:
            if total >= 50:
                break
            lines.append(row)
            total += 1

    lines.extend(["", "## 5. Рекомендации к тесту"])
    for index, angle in enumerate(top_angles[:5], start=1):
        headlines = getattr(angle, "generated_headlines", None)
        if headlines is None:
            headlines = angle.headlines
        headlines = headlines[:3]
        lines.extend(
            [
                f"### {index}. {angle.angle_text}",
                f"- Почему тестить первой: приоритет {angle.testing_priority.value}, сильная связь с текущей болью аудитории.",
                f"- Свежесть инфоповода: {angle.info_reason.relevance_period.value}.",
                f"- Сила триггера: {angle.info_reason.emotional_trigger.value}.",
                f"- Соответствие офферу: {angle.offer_connection}",
                "- 3 лучших заголовка:",
            ]
        )
        lines.extend([f"  - {headline.text}" for headline in headlines])

    lines.extend(["", "## 6. Риски"])
    for angle in top_angles[:5]:
        risk = getattr(angle.info_reason, "generated_risk", None)
        if risk is None:
            risk = angle.info_reason.risk_assessment
        if not risk:
            continue
        lines.extend(
            [
                f"### {angle.info_reason.title}",
                f"- Юридический риск: {risk.legal_risk}",
                f"- Риск бана платформой: {risk.platform_ban_risk}",
                f"- Риск негатива аудитории: {risk.audience_negative_risk}",
                f"- Репутационный риск: {risk.reputation_risk}",
                f"- Риск протухания: {risk.expiration_risk}",
                f"- Комментарий: {risk.risk_summary}",
            ]
        )

    lines.extend(["", "## 7. Срочность", "### 🔥 срочно, тестировать в течение 48 часов"])
    urgent = [a for a in angles if a.info_reason.relevance_period.value == "urgent_24_48h"]
    week = [a for a in angles if a.info_reason.relevance_period.value == "week"]
    evergreen = [a for a in angles if a.info_reason.relevance_period.value == "evergreen"]
    lines.extend([f"- {angle.angle_text}" for angle in urgent[:10]] or ["- Нет идей в этой группе"])
    lines.extend(["", "### ⏳ можно протестировать позже"])
    lines.extend([f"- {angle.angle_text}" for angle in week[:10]] or ["- Нет идей в этой группе"])
    lines.extend(["", "### ♻️ вечная тема"])
    lines.extend([f"- {angle.angle_text}" for angle in evergreen[:10]] or ["- Нет идей в этой группе"])

    lines.extend(["", "## 8. Обратная связь по прошлым выпускам"])
    worked = [item for item in previous_feedback if item.status.value == "worked"]
    failed = [item for item in previous_feedback if item.status.value in {"not_worked", "rejected"}]
    lines.append(f"- Что сработало: {', '.join(item.comment or f'идея {item.angle_id}' for item in worked) if worked else 'данных пока нет'}")
    lines.append(f"- Что не сработало: {', '.join(item.comment or f'идея {item.angle_id}' for item in failed) if failed else 'данных пока нет'}")
    lines.append("- Какие паттерны учитывать: усиливать связку с локальной болью, избегать спорных обещаний, быстрее тестировать срочные темы.")
    return "\n".join(lines)
