from typing import Annotated, Union

from pydantic import Discriminator, Tag, TypeAdapter

from app.schemas.base import (
    _persoon_request_discriminator_key,
    _persoon_response_discriminator_key,
)
from app.schemas.persoon.create import PersoonCreateAdmin, PersoonCreateBasic
from app.schemas.persoon.update import PersoonUpdateAdmin, PersoonUpdateBasic
from app.schemas.persoon.response import PersoonResponseFull, PersoonResponseAnoniem
from app import models


# ── Request unions ───────────────────────────────────────────────────

PersoonCreate = Annotated[
    Union[
        Annotated[PersoonCreateAdmin, Tag("admin")],
        Annotated[PersoonCreateBasic, Tag("basic")],
    ],
    Discriminator(_persoon_request_discriminator_key),
]

PersoonUpdate = Annotated[
    Union[
        Annotated[PersoonUpdateAdmin, Tag("admin")],
        Annotated[PersoonUpdateBasic, Tag("basic")],
    ],
    Discriminator(_persoon_request_discriminator_key),
]

# ── Response union ───────────────────────────────────────────────────

PersoonResponse = Annotated[
    Union[
        Annotated[PersoonResponseFull, Tag("full")],
        Annotated[PersoonResponseAnoniem, Tag("anoniem")],
    ],
    Discriminator(_persoon_response_discriminator_key),
]

_response_adapter = TypeAdapter(PersoonResponse)


def to_persoon_response(persoon: models.Persoon) -> PersoonResponse:
    return _response_adapter.validate_python(persoon, from_attributes=True)


__all__ = [
    "PersoonCreate",
    "PersoonCreateAdmin",
    "PersoonCreateBasic",
    "PersoonUpdate",
    "PersoonUpdateAdmin",
    "PersoonUpdateBasic",
    "PersoonResponse",
    "PersoonResponseFull",
    "PersoonResponseAnoniem",
    "to_persoon_response",
]