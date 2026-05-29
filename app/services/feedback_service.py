from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.angle import Angle
from app.models.feedback import Feedback
from app.models.report import Report
from app.schemas.feedback import FeedbackCreate


async def create_feedback(session: AsyncSession, report_id: int, payload: FeedbackCreate) -> Feedback:
    report = await session.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    angle = await session.get(Angle, payload.angle_id)
    if not angle:
        raise HTTPException(status_code=404, detail="Angle not found")
    feedback = Feedback(
        report_id=report_id,
        angle_id=payload.angle_id,
        status=payload.status,
        comment=payload.comment,
        result_metric=payload.result_metric,
    )
    session.add(feedback)
    await session.commit()
    await session.refresh(feedback)
    return feedback


async def list_feedback(session: AsyncSession, report_id: int) -> list[Feedback]:
    result = await session.execute(select(Feedback).where(Feedback.report_id == report_id).order_by(Feedback.id.desc()))
    return list(result.scalars().all())
