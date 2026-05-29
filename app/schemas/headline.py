from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import HeadlineFormat


class HeadlineRead(BaseModel):
    id: int
    angle_id: int
    text: str
    format: HeadlineFormat
    length_chars: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
