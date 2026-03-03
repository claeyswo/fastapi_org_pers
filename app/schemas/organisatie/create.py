from pydantic import BaseModel, Field


class OrganisatieCreate(BaseModel):
    naam: str = Field(max_length=255)

    def to_db_model(self):
        from app.dependencies import current_user
        from app.models.organisatie import Organisatie

        user = current_user.get()
        return Organisatie(
            **self.model_dump(),
            updated_at=datetime.now(ZoneInfo("Europe/Brussels")),
            updated_by=user.username if user and user.username else "ongekend",
        )