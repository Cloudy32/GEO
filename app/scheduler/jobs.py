import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.services.pipeline_service import PipelineService

logger = logging.getLogger(__name__)


async def run_all_geos_job() -> None:
    async with AsyncSessionLocal() as session:
        await PipelineService(session).run_all()


def create_scheduler() -> AsyncIOScheduler | None:
    settings = get_settings()
    if not settings.enable_scheduler:
        return None
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_all_geos_job,
        "interval",
        days=settings.scheduler_interval_days,
        id="run_all_geos_pipeline",
        replace_existing=True,
        max_instances=1,
    )
    logger.info("Scheduler enabled with interval_days=%s", settings.scheduler_interval_days)
    return scheduler
