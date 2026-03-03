from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Optional, Type


@dataclass(frozen=True)
class ResolvableRelation:
    """Declares how to resolve and apply a relation field.

    field_name:
      - name on the schema AND on the ORM object (e.g. "organisaties")
    model:
      - ORM class to resolve (e.g. Organisatie)
    extractor:
      - returns:
          None -> not provided / don't touch
          []   -> clear relation
          [..] -> set relation to resolved items
    """
    field_name: str
    model: Type[Any]
    extractor: Callable[[Any], list[int] | None]
    id_attr: str = "id"


class ResolvableSchemaMixin:
    __relations__: list[ResolvableRelation] = []