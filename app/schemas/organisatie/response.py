from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import SystemFields


class OrganisatieRef(BaseModel):
    id: int


class OrganisatieSummary(BaseModel):
    id: int
    naam: str


class OrganisatieResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    naam: str
    systemfields: SystemFields


def to_organisatie_response(organisatie) -> OrganisatieResponse:
    return OrganisatieResponse.model_validate(organisatie, from_attributes=True)