from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.enums import ZichtbaarheidEnum
from app.schemas.mixins import apply_system_fields
from app.schemas.organisatie.response import OrganisatieRef


class PersoonUpdateAdmin(BaseModel):
    """Admin can update all fields."""
    voornaam: Optional[str] = Field(None, max_length=120)
    organisaties: Optional[List[OrganisatieRef]] = None
    zichtbaarheid: Optional[ZichtbaarheidEnum] = None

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

    __relations__ = [
        ResolvableRelation(
            field_name="organisaties",
            model=Organisatie,
            extractor=lambda self: [ref.id for ref in self.organisaties] if self.organisaties else [],
        )
    ]

    def apply_to(self, persoon) -> None:
        provided = self.model_fields_set
        if "voornaam" in provided and self.voornaam is not None:
            persoon.voornaam = self.voornaam
        if "zichtbaarheid" in provided and self.zichtbaarheid is not None:
            persoon.zichtbaarheid = self.zichtbaarheid
        apply_system_fields(persoon)

    def get_organisatie_ids(self) -> List[int] | None:
        if "organisaties" not in self.model_fields_set:
            return None
        if self.organisaties is None:
            return []
        return [ref.id for ref in self.organisaties]


class PersoonUpdateBasic(BaseModel):
    """Basic user can only update voornaam."""
    voornaam: Optional[str] = Field(None, max_length=120)

    def apply_to(self, persoon, organisaties_orm: list = None) -> None:
        provided = self.model_fields_set
        if "voornaam" in provided and self.voornaam is not None:
            persoon.voornaam = self.voornaam
        # basic user never touches organisaties — ignore organisaties_orm
        apply_system_fields(persoon)

    def get_organisatie_ids(self) -> List[int] | None:
        return None