from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.feedback import FeedbackCreate, FeedbackRead
from app.services.feedback_service import create_feedback, list_feedback

router = APIRouter(tags=["feedback"])


@router.post("/reports/{report_id}/feedback", response_model=FeedbackRead, status_code=201)
async def add_feedback(report_id: int, payload: FeedbackCreate, session: AsyncSession = Depends(get_session)):
    return await create_feedback(session, report_id, payload)


@router.get("/reports/{report_id}/feedback", response_model=list[FeedbackRead])
async def get_feedback(report_id: int, session: AsyncSession = Depends(get_session)):
    return await list_feedback(session, report_id)
