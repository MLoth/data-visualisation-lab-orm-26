from datetime import datetime
from typing import TYPE_CHECKING, Optional

from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from models.birds import Bird, BirdPublic


class BirdSpottingBase(SQLModel):
    spotted_at: datetime
    location: str = Field(max_length=255)
    observer_name: str = Field(max_length=255, index=True)
    notes: Optional[str] = Field(default=None)

    @field_validator("location", "observer_name")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field may not be blank.")
        return cleaned


class BirdSpotting(BirdSpottingBase, table=True):
    __tablename__ = "birdspotting"

    id: Optional[int] = Field(default=None, primary_key=True)
    bird_id: int = Field(foreign_key="birds.id", index=True)
    bird: Optional["Bird"] = Relationship(back_populates="sightings")


class BirdSpottingCreate(BirdSpottingBase):
    bird_id: int


class BirdSpottingUpdate(SQLModel):
    bird_id: int | None = None
    spotted_at: datetime | None = None
    location: str | None = Field(default=None, max_length=255)
    observer_name: str | None = Field(default=None, max_length=255)
    notes: str | None = None

    @field_validator("location", "observer_name")
    @classmethod
    def validate_optional_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field may not be blank.")
        return cleaned


class BirdSpottingPublic(BirdSpottingBase):
    id: int
    bird_id: int


class BirdSpottingWithBird(BirdSpottingPublic):
    bird: "BirdPublic"
