from typing import Optional

from pydantic import BaseModel, Field


class OrganisatieUpdate(BaseModel):
    naam: Optional[str] = Field(None, max_length=255)

    def apply_to(self, organisatie) -> None:
        from app.dependencies import current_user

        provided = self.model_fields_set
        if "naam" in provided and self.naam is not None:
            organisatie.naam = self.naam

        user = current_user.get()
        organisatie.updated_at = datetime.now(ZoneInfo("Europe/Brussels"))
        organisatie.updated_by = user.username if user and user.username else "ongekend"