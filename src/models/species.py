from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from models.birds import Bird, BirdPublic


class SpeciesBase(SQLModel):
    name: str = Field(index=True, max_length=255)
    scientific_name: str = Field(max_length=255)
    family: str = Field(max_length=255)
    conservation_status: str = Field(max_length=100, index=True)
    wingspan_cm: Decimal = Field(max_digits=5, decimal_places=2, gt=0)


class Species(SpeciesBase, table=True):
    __tablename__ = "species"

    id: Optional[int] = Field(default=None, primary_key=True)
    birds: list["Bird"] = Relationship(back_populates="species")


class SpeciesCreate(SpeciesBase):
    pass


class SpeciesUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=255)
    scientific_name: str | None = Field(default=None, max_length=255)
    family: str | None = Field(default=None, max_length=255)
    conservation_status: str | None = Field(default=None, max_length=100)
    wingspan_cm: Decimal | None = Field(
        default=None, max_digits=5, decimal_places=2, gt=0
    )


class SpeciesPublic(SpeciesBase):
    id: int


class SpeciesWithBirds(SpeciesPublic):
    birds: list["BirdPublic"] = []
