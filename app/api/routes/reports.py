from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.report import Report
from app.schemas.report import ReportRead

router = APIRouter(tags=["reports"])


@router.get("/reports", response_model=list[ReportRead])
async def list_reports(session: AsyncSession = Depends(get_session)) -> list[Report]:
    result = await session.execute(select(Report).order_by(Report.generated_at.desc(), Report.id.desc()))
    return list(result.scalars().all())


@router.get("/reports/{report_id}", response_model=ReportRead)
async def get_report(report_id: int, session: AsyncSession = Depends(get_session)) -> Report:
    report = await session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.get("/geos/{geo_id}/latest-report", response_model=ReportRead)
async def get_latest_report(geo_id: int, session: AsyncSession = Depends(get_session)) -> Report:
    result = await session.execute(
        select(Report).where(Report.geo_id == geo_id).order_by(Report.generated_at.desc(), Report.id.desc()).limit(1)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
