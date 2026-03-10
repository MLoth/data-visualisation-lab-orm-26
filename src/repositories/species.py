from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from models.species import Species, SpeciesCreate, SpeciesPublic, SpeciesUpdate, SpeciesWithBirds


class SpeciesRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(
        self,
        conservation_status: str | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[SpeciesPublic]:
        statement = select(Species)
        if conservation_status:
            statement = statement.where(Species.conservation_status == conservation_status)
        statement = statement.offset(offset).limit(limit)
        items = self.session.exec(statement).all()
        return [SpeciesPublic.model_validate(item) for item in items]

    def get_one(self, species_id: int) -> SpeciesWithBirds | None:
        statement = (
            select(Species)
            .where(Species.id == species_id)
            .options(selectinload(Species.birds))
        )
        item = self.session.exec(statement).first()
        return SpeciesWithBirds.model_validate(item) if item is not None else None

    def insert(self, payload: SpeciesCreate) -> SpeciesPublic:
        item = Species.model_validate(payload)
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return SpeciesPublic.model_validate(item)

    def update(self, species_id: int, payload: SpeciesUpdate) -> SpeciesPublic | None:
        item = self.session.get(Species, species_id)
        if item is None:
            return None

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, key, value)

        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return SpeciesPublic.model_validate(item)

    def delete(self, species_id: int) -> bool:
        item = self.session.get(Species, species_id)
        if item is None:
            return False

        self.session.delete(item)
        self.session.commit()
        return True
