from dataclasses import dataclass
from hashlib import md5

from app.core.config import get_settings
from app.models.enums import (
    CreativeType,
    EmotionalTrigger,
    HeadlineFormat,
    InfoCategory,
    RelevancePeriod,
    TestingPriority,
)
from app.services.news_collector import CollectedNewsItem


@dataclass
class ClassificationResult:
    category: InfoCategory
    emotional_trigger: EmotionalTrigger
    relevance_period: RelevancePeriod
    short_description: str
    reliability_score: float


@dataclass
class AngleResult:
    angle_text: str
    offer_connection: str
    audience_pain: str
    creative_type: CreativeType
    testing_priority: TestingPriority


@dataclass
class HeadlineResult:
    text: str
    format: HeadlineFormat


@dataclass
class RiskResult:
    legal_risk: str
    platform_ban_risk: str
    audience_negative_risk: str
    reputation_risk: str
    expiration_risk: str
    risk_summary: str


class BaseLLMProvider:
    async def classify_info_reason(self, item: CollectedNewsItem) -> ClassificationResult:
        raise NotImplementedError

    async def generate_angles(self, title: str, description: str) -> list[AngleResult]:
        raise NotImplementedError

    async def generate_headlines(self, angle_text: str) -> list[HeadlineResult]:
        raise NotImplementedError

    async def assess_risks(self, title: str, category: InfoCategory) -> RiskResult:
        raise NotImplementedError

    async def rank_ideas(self, angles: list) -> list:
        raise NotImplementedError

    async def generate_report_summary(self, context: str) -> str:
        raise NotImplementedError


class MockLLMProvider(BaseLLMProvider):
    async def classify_info_reason(self, item: CollectedNewsItem) -> ClassificationResult:
        text = f"{item.title} {item.summary}".lower()
        if any(word in text for word in ["цены", "доход", "тариф", "эконом"]):
            category = InfoCategory.prices_salaries
            trigger = EmotionalTrigger.money
        elif any(word in text for word in ["банк", "налог", "комисс"]):
            category = InfoCategory.banks_taxes
            trigger = EmotionalTrigger.trust
        elif any(word in text for word in ["скандал", "спор"]):
            category = InfoCategory.scandal
            trigger = EmotionalTrigger.conflict
        elif any(word in text for word in ["вирус", "просмотр"]):
            category = InfoCategory.viral
            trigger = EmotionalTrigger.curiosity
        else:
            category = InfoCategory.social
            trigger = EmotionalTrigger.opportunity
        urgent = any(word in text for word in ["снова", "новый", "скандал", "вирус"])
        return ClassificationResult(
            category=category,
            emotional_trigger=trigger,
            relevance_period=RelevancePeriod.urgent_24_48h if urgent else RelevancePeriod.week,
            short_description=item.summary[:350] or f"Локальный инфоповод: {item.title}",
            reliability_score=0.8,
        )

    async def generate_angles(self, title: str, description: str) -> list[AngleResult]:
        return [
            AngleResult(
                angle_text=f"Показать, как {title.lower()} влияет на ежедневные решения аудитории",
                offer_connection="Связать оффер с быстрым способом снизить тревожность и получить контроль.",
                audience_pain="Люди боятся переплатить, ошибиться с выбором или пропустить выгодный момент.",
                creative_type=CreativeType.news,
                testing_priority=TestingPriority.A,
            ),
            AngleResult(
                angle_text=f"Разобрать скрытую выгоду на фоне темы: {title}",
                offer_connection="Подать продукт как практичный ответ на свежую локальную проблему.",
                audience_pain="Аудитория устала от сложных условий и хочет понятное решение.",
                creative_type=CreativeType.analytical,
                testing_priority=TestingPriority.B,
            ),
            AngleResult(
                angle_text=f"Личная история героя, который столкнулся с ситуацией: {title.lower()}",
                offer_connection="Через историю привести к мягкому CTA и тесту гипотезы.",
                audience_pain="Есть недоверие к прямой рекламе, но хорошо работает узнаваемый бытовой сюжет.",
                creative_type=CreativeType.personal_story,
                testing_priority=TestingPriority.B,
            ),
        ]

    async def generate_headlines(self, angle_text: str) -> list[HeadlineResult]:
        seed = md5(angle_text.encode("utf-8")).hexdigest()[:4]
        return [
            HeadlineResult(text=f"Почему эта новость #{seed} может ударить по вашему бюджету?", format=HeadlineFormat.question),
            HeadlineResult(text=f"3 вывода из инфоповода, которые стоит проверить уже сегодня", format=HeadlineFormat.number),
            HeadlineResult(text=f"Пока все спорят, внимательные пользователи находят выгоду", format=HeadlineFormat.benefit),
        ]

    async def assess_risks(self, title: str, category: InfoCategory) -> RiskResult:
        high_sensitive = category in {InfoCategory.politics, InfoCategory.scandal, InfoCategory.fears}
        return RiskResult(
            legal_risk="medium" if high_sensitive else "low",
            platform_ban_risk="medium" if high_sensitive else "low",
            audience_negative_risk="medium",
            reputation_risk="medium" if high_sensitive else "low",
            expiration_risk="high" if category in {InfoCategory.viral, InfoCategory.scandal} else "medium",
            risk_summary="Использовать нейтральные формулировки, не обещать гарантированный результат и избегать персональных обвинений.",
        )

    async def rank_ideas(self, angles: list) -> list:
        priority = {TestingPriority.A: 0, TestingPriority.B: 1, TestingPriority.C: 2}
        return sorted(angles, key=lambda angle: priority.get(angle.testing_priority, 9))[:5]

    async def generate_report_summary(self, context: str) -> str:
        return "Главный фокус выпуска: быстрые тесты на свежих локальных тревогах, деньгах, доверии и практической выгоде."


class OpenAILLMProvider(BaseLLMProvider):
    def __init__(self) -> None:
        self.settings = get_settings()
        self.fallback = MockLLMProvider()

    async def classify_info_reason(self, item: CollectedNewsItem) -> ClassificationResult:
        return await self.fallback.classify_info_reason(item)

    async def generate_angles(self, title: str, description: str) -> list[AngleResult]:
        return await self.fallback.generate_angles(title, description)

    async def generate_headlines(self, angle_text: str) -> list[HeadlineResult]:
        return await self.fallback.generate_headlines(angle_text)

    async def assess_risks(self, title: str, category: InfoCategory) -> RiskResult:
        return await self.fallback.assess_risks(title, category)

    async def rank_ideas(self, angles: list) -> list:
        return await self.fallback.rank_ideas(angles)

    async def generate_report_summary(self, context: str) -> str:
        return await self.fallback.generate_report_summary(context)


def get_llm_provider() -> BaseLLMProvider:
    settings = get_settings()
    if settings.llm_provider.lower() == "openai" and settings.openai_api_key:
        return OpenAILLMProvider()
    return MockLLMProvider()
