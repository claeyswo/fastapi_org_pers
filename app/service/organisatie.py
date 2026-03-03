from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.service.errors import handle_integrity_error
from app.dependencies import current_resource
from app.models.organisatie import Organisatie
from app.schemas.organisatie.create import OrganisatieCreate
from app.schemas.organisatie.update import OrganisatieUpdate


async def get_organisatie(db: AsyncSession, organisatie_id: int) -> Optional[Organisatie]:
    result = await db.execute(
        select(Organisatie).where(Organisatie.id == organisatie_id)
    )
    return result.scalars().first()


async def get_organisaties(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> List[Organisatie]:
    result = await db.execute(select(Organisatie).offset(skip).limit(limit))
    return list(result.scalars().all())


async def create_organisatie(db: AsyncSession, data: OrganisatieCreate) -> Organisatie:
    organisatie = data.to_db_model()
    db.add(organisatie)
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise handle_integrity_error(exc)
    await db.refresh(organisatie)
    return organisatie


async def update_organisatie(db: AsyncSession, data: OrganisatieUpdate) -> Organisatie:
    organisatie = current_resource.get()
    data.apply_to(organisatie)
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise handle_integrity_error(exc)
    await db.refresh(organisatie)
    return organisatie


async def delete_organisatie(db: AsyncSession) -> None:
    organisatie = current_resource.get()
    await db.delete(organisatie)
    await db.flush()