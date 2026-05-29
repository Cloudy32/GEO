from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import feedback, geos, health, pipeline, reports, sources
from app.core.logging import configure_logging
from app.scheduler.jobs import create_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    scheduler = create_scheduler()
    if scheduler:
        scheduler.start()
    try:
        yield
    finally:
        if scheduler:
            scheduler.shutdown(wait=False)


app = FastAPI(title="AI GEO Info Reason Monitor", version="0.1.0", lifespan=lifespan)
app.include_router(health.router)
app.include_router(geos.router)
app.include_router(sources.router)
app.include_router(pipeline.router)
app.include_router(reports.router)
app.include_router(feedback.router)
