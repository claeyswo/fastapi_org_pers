from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.enums import ZichtbaarheidEnum
from app.schemas.common import SystemFields
from app.schemas.organisatie.response import OrganisatieSummary


class PersoonResponseFull(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    voornaam: str
    zichtbaarheid: ZichtbaarheidEnum
    systemfields: SystemFields
    organisaties: List[OrganisatieSummary] | None = None


class PersoonResponseAnoniem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    voornaam: str
    zichtbaarheid: ZichtbaarheidEnum

    @field_validator("voornaam", mode="before")
    @classmethod
    def set_voornaam_anoniem(cls, value):
        return "Anoniem"