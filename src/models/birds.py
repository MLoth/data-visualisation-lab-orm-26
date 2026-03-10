from typing import TYPE_CHECKING, Optional

from pydantic import field_validator
from sqlalchemy import CheckConstraint, Column, Integer
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from models.birdspotting import BirdSpotting, BirdSpottingPublic
    from models.species import Species, SpeciesPublic


class BirdBase(SQLModel):
    nickname: str = Field(max_length=255)
    ring_code: str = Field(max_length=100, unique=True, index=True)
    age: int = Field(
        ge=0,
        sa_column=Column(Integer, CheckConstraint("age >= 0"), nullable=False),
    )

    @field_validator("nickname", "ring_code")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field may not be blank.")
        return cleaned


class Bird(BirdBase, table=True):
    __tablename__ = "birds"

    id: Optional[int] = Field(default=None, primary_key=True)
    species_id: int = Field(foreign_key="species.id", index=True)
    species: Optional["Species"] = Relationship(back_populates="birds")
    sightings: list["BirdSpotting"] = Relationship(back_populates="bird")


class BirdCreate(BirdBase):
    species_id: int


class BirdUpdate(SQLModel):
    nickname: str | None = Field(default=None, max_length=255)
    ring_code: str | None = Field(default=None, max_length=100)
    age: int | None = Field(default=None, ge=0)
    species_id: int | None = None

    @field_validator("nickname", "ring_code")
    @classmethod
    def validate_optional_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field may not be blank.")
        return cleaned


class BirdPublic(BirdBase):
    id: int
    species_id: int


class BirdWithSpecies(BirdPublic):
    species: "SpeciesPublic"


class BirdWithSightings(BirdPublic):
    sightings: list["BirdSpottingPublic"] = []
