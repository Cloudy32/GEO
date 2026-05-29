from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.report import PipelineRunResponse, RunAllItem
from app.services.pipeline_service import PipelineService

router = APIRouter(tags=["pipeline"])


@router.post("/geos/{geo_id}/run", response_model=PipelineRunResponse)
async def run_geo_pipeline(geo_id: int, session: AsyncSession = Depends(get_session)) -> PipelineRunResponse:
    return await PipelineService(session).run_for_geo(geo_id)


@router.post("/run-all", response_model=list[RunAllItem])
async def run_all_pipeline(session: AsyncSession = Depends(get_session)) -> list[RunAllItem]:
    return await PipelineService(session).run_all()
