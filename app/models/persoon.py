from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import relationship

from app.enums import ZichtbaarheidEnum
from app.models.base import Base
from app.models.relations import persoon_organisatie


class Persoon(Base):
    __tablename__ = "persoon"

    id = Column(Integer, primary_key=True)
    voornaam = Column(String(length=255), nullable=False, unique=True)
    zichtbaarheid = Column(
        SAEnum(ZichtbaarheidEnum, name="zichtbaarheid_enum"),
        nullable=False,
        default=ZichtbaarheidEnum.publiek,
        server_default="publiek",
    )
    organisaties = relationship(
        "Organisatie",
        secondary=persoon_organisatie,
        back_populates="personen",
    )

    # system fields
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_by = Column(String(length=120), nullable=False, default="ongekend")

    @property
    def systemfields(self) -> dict:
        return {"updated_at": self.updated_at, "updated_by": self.updated_by}

    # ── Authorization ────────────────────────────────────────────────

    def can_read(self, user) -> bool:
        """Publiek personen can be read by anyone.
        Privaat personen require personen:read-basic scope."""
        if self.zichtbaarheid == ZichtbaarheidEnum.publiek:
            return True
        return "personen:read-basic" in user.scopes

    def can_create(self, user) -> bool:
        return "personen:write" in user.scopes

    def can_edit(self, user) -> bool:
        return "personen:edit" in user.scopes

    def can_delete(self, user) -> bool:
        return "personen:write" in user.scopes