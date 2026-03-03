from sqlalchemy import Table, Column, Integer, ForeignKey

from app.models.base import Base

persoon_organisatie = Table(
    "persoon_organisatie",
    Base.metadata,
    Column(
        "persoon_id",
        Integer,
        ForeignKey("persoon.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "organisatie_id",
        Integer,
        ForeignKey("organisatie.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)