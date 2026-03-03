from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.enums import ZichtbaarheidEnum
from app.schemas.mixins import get_system_fields
from app.schemas.organisatie.response import OrganisatieRef
from app.schemas.resolvable import ResolvableSchemaMixin, ResolvableRelation


class _OrganisatieValidatorMixin:
    @field_validator("organisaties")
    @classmethod
    def validate_organisaties(cls, value):
        if value is None:
            return value
        ids = [ref.id for ref in value]
        duplicates = {oid for oid in ids if ids.count(oid) > 1}
        if duplicates:
            raise ValueError(
                f"Duplicate organisatie ids are not allowed. Duplicates: {sorted(duplicates)}"
            )
        return value


class PersoonCreateAdmin(ResolvableSchemaMixin, _OrganisatieValidatorMixin, BaseModel):
    """Admin can set zichtbaarheid and attach organisaties on create."""
    voornaam: str = Field(max_length=120)
    organisaties: List[OrganisatieRef] | None = None
    zichtbaarheid: ZichtbaarheidEnum = ZichtbaarheidEnum.publiek

    __relations__ = [
        ResolvableRelation(
            field_name="organisaties",
            model=Organisatie,
            extractor=lambda self: [ref.id for ref in self.organisaties] if self.organisaties else [],
        )
    ]

    def to_db_model(self):
        from app.models.persoon import Persoon

        data = self.model_dump()
        data.pop("organisaties", None)
        persoon = Persoon(**data, **get_system_fields())
        return persoon

    def get_organisatie_ids(self) -> List[int]:
        if not self.organisaties:
            return []
        return [ref.id for ref in self.organisaties]


class PersoonCreateBasic(BaseModel):
    """Basic user can only set voornaam. Zichtbaarheid defaults to publiek."""
    voornaam: str = Field(max_length=120)

    def to_db_model(self):
        from app.models.persoon import Persoon

        persoon = Persoon(
            voornaam=self.voornaam,
            zichtbaarheid=ZichtbaarheidEnum.publiek,
            **get_system_fields(),
        )
        return persoon

    def get_organisatie_ids(self) -> List[int]:
        return []