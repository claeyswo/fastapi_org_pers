from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.service.resolve import resolve_by_ids
from app.schemas.resolvable import ResolvableSchemaMixin


async def resolve_relations(db: AsyncSession, schema: Any) -> dict[str, list[Any] | None]:
    """Resolve all declared relations.

    Returns {field_name: resolved_list_or_None}
    - None means: don't touch this relation
    - [] means: clear relation
    """
    if not isinstance(schema, ResolvableSchemaMixin):
        return {}

    resolved: dict[str, list[Any] | None] = {}
    for rel in schema.__relations__:
        ids = rel.extractor(schema)
        if ids is None:
            resolved[rel.field_name] = None
            continue
        resolved[rel.field_name] = await resolve_by_ids(
            db, rel.model, ids, id_attr=rel.id_attr
        )
    return resolved


def apply_relations(target_obj: Any, resolved: dict[str, list[Any] | None]) -> None:
    """Apply resolved relations to an ORM object generically."""
    for attr, items in resolved.items():
        if items is None:
            continue  # untouched
        setattr(target_obj, attr, items)