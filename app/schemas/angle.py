from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import CreativeType, TestingPriority


class AngleRead(BaseModel):
    id: int
    info_reason_id: int
    angle_text: str
    offer_connection: str
    audience_pain: str
    creative_type: CreativeType
    testing_priority: TestingPriority
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
