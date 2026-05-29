from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.geo import Geo
from app.schemas.geo import GeoCreate, GeoRead, GeoUpdate

router = APIRouter(prefix="/geos", tags=["geos"])


@router.post("", response_model=GeoRead, status_code=201)
async def create_geo(payload: GeoCreate, session: AsyncSession = Depends(get_session)) -> Geo:
    geo = Geo(**payload.model_dump())
    session.add(geo)
    await session.commit()
    await session.refresh(geo)
    return geo


@router.get("", response_model=list[GeoRead])
async def list_geos(session: AsyncSession = Depends(get_session)) -> list[Geo]:
    result = await session.execute(select(Geo).order_by(Geo.id))
    return list(result.scalars().all())


@router.get("/{geo_id}", response_model=GeoRead)
async def get_geo(geo_id: int, session: AsyncSession = Depends(get_session)) -> Geo:
    geo = await session.get(Geo, geo_id)
    if not geo:
        raise HTTPException(status_code=404, detail="Geo not found")
    return geo


@router.patch("/{geo_id}", response_model=GeoRead)
async def update_geo(geo_id: int, payload: GeoUpdate, session: AsyncSession = Depends(get_session)) -> Geo:
    geo = await session.get(Geo, geo_id)
    if not geo:
        raise HTTPException(status_code=404, detail="Geo not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(geo, key, value)
    await session.commit()
    await session.refresh(geo)
    return geo


@router.delete("/{geo_id}", status_code=204)
async def delete_geo(geo_id: int, session: AsyncSession = Depends(get_session)) -> Response:
    geo = await session.get(Geo, geo_id)
    if not geo:
        raise HTTPException(status_code=404, detail="Geo not found")
    await session.delete(geo)
    await session.commit()
    return Response(status_code=204)
