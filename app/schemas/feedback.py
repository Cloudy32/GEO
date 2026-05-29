from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import FeedbackStatus


class FeedbackCreate(BaseModel):
    angle_id: int
    status: FeedbackStatus = FeedbackStatus.pending
    comment: str = ""
    result_metric: float | None = None


class FeedbackRead(BaseModel):
    id: int
    report_id: int
    angle_id: int
    status: FeedbackStatus
    comment: str
    result_metric: float | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
