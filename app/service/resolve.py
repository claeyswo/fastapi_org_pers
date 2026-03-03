from __future__ import annotations

from typing import Iterable, TypeVar, Type, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

ModelT = TypeVar("ModelT")


async def resolve_by_ids(
    db: AsyncSession,
    model: Type[ModelT],
    ids: Iterable[int],
    *,
    id_attr: str = "id",
    strict: bool = True,
    not_found_message: str | None = None,
) -> List[ModelT]:
    """Resolve ORM objects by ids.

    - strict=True: raise ValueError if any ids missing
    - strict=False: return found objects only
    """
    ids_list = list(ids)
    if not ids_list:
        return []

    col = getattr(model, id_attr)

    stmt = select(model).where(col.in_(ids_list))
    result = await db.execute(stmt)
    found = list(result.scalars().all())

    if strict and len(found) != len(set(ids_list)):
        found_ids = {getattr(obj, id_attr) for obj in found}
        missing = sorted(set(ids_list) - found_ids)
        msg = not_found_message or f"{model.__name__} not found for ids: {missing}"
        raise ValueError(msg)

    return found