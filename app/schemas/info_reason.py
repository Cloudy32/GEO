from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import EmotionalTrigger, InfoCategory, RelevancePeriod


class InfoReasonRead(BaseModel):
    id: int
    geo_id: int
    source_id: int | None
    title: str
    source_url: str
    published_at: datetime | None
    category: InfoCategory
    short_description: str
    emotional_trigger: EmotionalTrigger
    relevance_period: RelevancePeriod
    reliability_score: float

    model_config = ConfigDict(from_attributes=True)
