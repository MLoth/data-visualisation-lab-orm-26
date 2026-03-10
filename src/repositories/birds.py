from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from models.birds import Bird, BirdCreate, BirdUpdate, BirdWithSpecies
from models.species import Species


class BirdRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(
        self,
        species_id: int | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[BirdWithSpecies]:
        statement = select(Bird).options(selectinload(Bird.species))
        if species_id is not None:
            statement = statement.where(Bird.species_id == species_id)
        statement = statement.offset(offset).limit(limit)
        items = self.session.exec(statement).all()
        return [BirdWithSpecies.model_validate(item) for item in items]

    def get_one(self, bird_id: int) -> BirdWithSpecies | None:
        statement = select(Bird).where(Bird.id == bird_id).options(selectinload(Bird.species))
        item = self.session.exec(statement).first()
        return BirdWithSpecies.model_validate(item) if item is not None else None

    def insert(self, payload: BirdCreate) -> BirdWithSpecies | None:
        species = self.session.get(Species, payload.species_id)
        if species is None:
            return None

        bird = Bird.model_validate(payload)
        self.session.add(bird)
        self.session.commit()
        self.session.refresh(bird)
        return self.get_one(bird.id)

    def ring_code_exists(self, ring_code: str) -> bool:
        statement = select(Bird.id).where(Bird.ring_code == ring_code)
        return self.session.exec(statement).first() is not None

    def update(self, bird_id: int, payload: BirdUpdate) -> BirdWithSpecies | None:
        bird = self.session.get(Bird, bird_id)
        if bird is None:
            return None

        changes = payload.model_dump(exclude_unset=True)
        species_id = changes.get("species_id")
        if species_id is not None and self.session.get(Species, species_id) is None:
            return None

        for key, value in changes.items():
            setattr(bird, key, value)

        self.session.add(bird)
        self.session.commit()
        self.session.refresh(bird)
        return self.get_one(bird.id)

    def delete(self, bird_id: int) -> bool:
        bird = self.session.get(Bird, bird_id)
        if bird is None:
            return False

        self.session.delete(bird)
        self.session.commit()
        return True
