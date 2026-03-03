from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.models.relations import persoon_organisatie


class Organisatie(Base):
    __tablename__ = "organisatie"

    id = Column(Integer, primary_key=True)
    naam = Column(String(length=255), nullable=False, unique=True)
    personen = relationship(
        "Persoon",
        secondary=persoon_organisatie,
        back_populates="organisaties",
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
        return True  # organisaties are always readable

    def can_create(self, user) -> bool:
        return "organisaties:write" in user.scopes

    def can_edit(self, user) -> bool:
        return "organisaties:edit" in user.scopes

    def can_delete(self, user) -> bool:
        return "organisaties:write" in user.scopes