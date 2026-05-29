from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import SourceType


class SourceBase(BaseModel):
    name: str
    url: str
    source_type: SourceType = SourceType.rss
    is_active: bool = True


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: str | None = None
    url: str | None = None
    source_type: SourceType | None = None
    is_active: bool | None = None


class SourceRead(SourceBase):
    id: int
    geo_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
