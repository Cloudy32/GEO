from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PipelineRunResponse(BaseModel):
    report_id: int
    geo_id: int
    info_reasons_count: int
    angles_count: int
    headlines_count: int
    status: str


class RunAllItem(BaseModel):
    geo_id: int
    status: str
    report_id: int | None = None
    error: str | None = None


class ReportRead(BaseModel):
    id: int
    geo_id: int
    generated_at: datetime
    period_start: datetime
    period_end: datetime
    responsible_lead: str
    previous_report_id: int | None
    markdown_content: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
