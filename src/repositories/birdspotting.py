from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from models.birds import Bird
from models.birdspotting import (
    BirdSpotting,
    BirdSpottingCreate,
    BirdSpottingUpdate,
    BirdSpottingWithBird,
)


class BirdSpottingRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(
        self,
        observer_name: str | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[BirdSpottingWithBird]:
        statement = select(BirdSpotting).options(selectinload(BirdSpotting.bird))
        if observer_name:
            statement = statement.where(BirdSpotting.observer_name == observer_name)
        statement = statement.offset(offset).limit(limit)
        items = self.session.exec(statement).all()
        return [BirdSpottingWithBird.model_validate(item) for item in items]

    def get_one(self, spotting_id: int) -> BirdSpottingWithBird | None:
        statement = (
            select(BirdSpotting)
            .where(BirdSpotting.id == spotting_id)
            .options(selectinload(BirdSpotting.bird))
        )
        item = self.session.exec(statement).first()
        return BirdSpottingWithBird.model_validate(item) if item is not None else None

    def insert(self, payload: BirdSpottingCreate) -> BirdSpottingWithBird | None:
        bird = self.session.get(Bird, payload.bird_id)
        if bird is None:
            return None

        item = BirdSpotting.model_validate(payload)
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return self.get_one(item.id)

    def update(self, spotting_id: int, payload: BirdSpottingUpdate) -> BirdSpottingWithBird | None:
        item = self.session.get(BirdSpotting, spotting_id)
        if item is None:
            return None

        changes = payload.model_dump(exclude_unset=True)
        bird_id = changes.get("bird_id")
        if bird_id is not None and self.session.get(Bird, bird_id) is None:
            return None

        for key, value in changes.items():
            setattr(item, key, value)

        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return self.get_one(item.id)

    def delete(self, spotting_id: int) -> bool:
        item = self.session.get(BirdSpotting, spotting_id)
        if item is None:
            return False

        self.session.delete(item)
        self.session.commit()
        return True
