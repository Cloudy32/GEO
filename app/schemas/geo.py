from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GeoBase(BaseModel):
    name: str
    country_code: str
    language: str = "ru"
    is_active: bool = True


class GeoCreate(GeoBase):
    pass


class GeoUpdate(BaseModel):
    name: str | None = None
    country_code: str | None = None
    language: str | None = None
    is_active: bool | None = None


class GeoRead(GeoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
