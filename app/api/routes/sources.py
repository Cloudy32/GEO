from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.geo import Geo
from app.models.source import Source
from app.schemas.source import SourceCreate, SourceRead, SourceUpdate

router = APIRouter(tags=["sources"])


@router.post("/geos/{geo_id}/sources", response_model=SourceRead, status_code=201)
async def create_source(geo_id: int, payload: SourceCreate, session: AsyncSession = Depends(get_session)) -> Source:
    if not await session.get(Geo, geo_id):
        raise HTTPException(status_code=404, detail="Geo not found")
    source = Source(geo_id=geo_id, **payload.model_dump())
    session.add(source)
    await session.commit()
    await session.refresh(source)
    return source


@router.get("/geos/{geo_id}/sources", response_model=list[SourceRead])
async def list_geo_sources(geo_id: int, session: AsyncSession = Depends(get_session)) -> list[Source]:
    if not await session.get(Geo, geo_id):
        raise HTTPException(status_code=404, detail="Geo not found")
    result = await session.execute(select(Source).where(Source.geo_id == geo_id).order_by(Source.id))
    return list(result.scalars().all())


@router.get("/sources/{source_id}", response_model=SourceRead)
async def get_source(source_id: int, session: AsyncSession = Depends(get_session)) -> Source:
    source = await session.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.patch("/sources/{source_id}", response_model=SourceRead)
async def update_source(source_id: int, payload: SourceUpdate, session: AsyncSession = Depends(get_session)) -> Source:
    source = await session.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(source, key, value)
    await session.commit()
    await session.refresh(source)
    return source


@router.delete("/sources/{source_id}", status_code=204)
async def delete_source(source_id: int, session: AsyncSession = Depends(get_session)) -> Response:
    source = await session.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    await session.delete(source)
    await session.commit()
    return Response(status_code=204)
