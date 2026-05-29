from enum import StrEnum


class SourceType(StrEnum):
    top_media = "top_media"
    local_media = "local_media"
    tabloid = "tabloid"
    rss = "rss"
    twitter = "twitter"
    tiktok = "tiktok"
    telegram = "telegram"
    forum = "forum"
    other = "other"


class InfoCategory(StrEnum):
    economy = "economy"
    politics = "politics"
    social = "social"
    celebrity = "celebrity"
    scandal = "scandal"
    banks_taxes = "banks_taxes"
    prices_salaries = "prices_salaries"
    viral = "viral"
    fears = "fears"
    other = "other"


class EmotionalTrigger(StrEnum):
    money = "money"
    crisis = "crisis"
    opportunity = "opportunity"
    fear = "fear"
    trust = "trust"
    conflict = "conflict"
    curiosity = "curiosity"
    other = "other"


class RelevancePeriod(StrEnum):
    urgent_24_48h = "urgent_24_48h"
    week = "week"
    evergreen = "evergreen"


class CreativeType(StrEnum):
    news = "news"
    emotional = "emotional"
    exposure = "exposure"
    personal_story = "personal_story"
    analytical = "analytical"
    other = "other"


class TestingPriority(StrEnum):
    A = "A"
    B = "B"
    C = "C"


class HeadlineFormat(StrEnum):
    question = "question"
    shock = "shock"
    number = "number"
    quote = "quote"
    intrigue = "intrigue"
    benefit = "benefit"
    fear = "fear"
    other = "other"


class FeedbackStatus(StrEnum):
    worked = "worked"
    not_worked = "not_worked"
    pending = "pending"
    rejected = "rejected"
