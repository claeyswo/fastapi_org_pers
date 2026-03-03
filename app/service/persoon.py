from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.service.errors import handle_integrity_error
from app.dependencies import current_resource
from app.models.persoon import Persoon
from app.schemas.persoon.create import PersoonCreate
from app.schemas.persoon.update import PersoonUpdate


async def get_persoon(db: AsyncSession, persoon_id: int) -> Optional[Persoon]:
    stmt = (
        select(Persoon)
        .options(selectinload(Persoon.organisaties))
        .where(Persoon.id == persoon_id)
    )
    return await db.scalar(stmt)


async def get_personen(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> List[Persoon]:
    stmt = (
        select(Persoon)
        .options(selectinload(Persoon.organisaties))
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_persoon(db: AsyncSession, data) -> Persoon:
    resolved = await resolve_relations(db, data)
    persoon = data.to_db_model()
    apply_relations(persoon, resolved)

    db.add(persoon)
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise handle_integrity_error(exc)
    await db.refresh(persoon, attribute_names=["organisaties"])
    return persoon


async def update_persoon(
    db: AsyncSession, data: PersoonUpdate,
) -> Persoon:
    persoon = current_resource.get()
    resolved = await resolve_relations(db, data)
    apply_relations(persoon, resolved)  # sets persoon.organisaties if provided

    data.apply_to(persoon)  # scalar fields only
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise handle_integrity_error(exc)
    await db.refresh(persoon, attribute_names=["organisaties"])
    return persoon


async def delete_persoon(db: AsyncSession) -> None:
    persoon = current_resource.get()
    await db.delete(persoon)
    await db.flush()


# ── Private ──────────────────────────────────────────────────────────


async def _resolve_organisaties(
    db: AsyncSession, ids: List[int]
) -> List[Organisatie]:
    if not ids:
        return []
    stmt = select(Organisatie).where(Organisatie.id.in_(ids))
    result = await db.execute(stmt)
    found = list(result.scalars().all())
    if len(found) != len(ids):
        missing = set(ids) - {o.id for o in found}
        raise ValueError(f"Organisaties niet gevonden voor ids: {sorted(missing)}")
    return found