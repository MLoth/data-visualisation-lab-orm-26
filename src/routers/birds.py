from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from common_models import DeleteResponse
from database import get_session
from models.birds import BirdCreate, BirdUpdate, BirdWithSpecies
from repositories.birds import BirdRepository

router = APIRouter(prefix="/birds", tags=["Birds"])


def get_bird_repository(
    session: Annotated[Session, Depends(get_session)],
) -> BirdRepository:
    return BirdRepository(session)


@router.get("/", response_model=list[BirdWithSpecies], status_code=status.HTTP_200_OK)
def get_birds(
    repo: Annotated[BirdRepository, Depends(get_bird_repository)],
    species_id: int | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[BirdWithSpecies]:
    """Return all birds with their linked species."""
    return repo.get_all(species_id=species_id, offset=offset, limit=limit)


@router.get("/{bird_id}", response_model=BirdWithSpecies, status_code=status.HTTP_200_OK)
def get_bird_by_id(
    bird_id: int,
    repo: Annotated[BirdRepository, Depends(get_bird_repository)],
) -> BirdWithSpecies:
    """Return one bird with its species."""
    bird = repo.get_one(bird_id)
    if bird is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bird not found.")
    return bird


@router.post("/", response_model=BirdWithSpecies, status_code=status.HTTP_201_CREATED)
def create_bird(
    payload: BirdCreate,
    repo: Annotated[BirdRepository, Depends(get_bird_repository)],
) -> BirdWithSpecies:
    """Create a bird that belongs to an existing species."""
    if repo.ring_code_exists(payload.ring_code):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ring code already exists.")

    bird = repo.insert(payload)
    if bird is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Species does not exist.")
    return bird


@router.put("/{bird_id}", response_model=BirdWithSpecies, status_code=status.HTTP_200_OK)
def update_bird(
    bird_id: int,
    payload: BirdUpdate,
    repo: Annotated[BirdRepository, Depends(get_bird_repository)],
) -> BirdWithSpecies:
    """Update an existing bird."""
    if payload.ring_code and repo.ring_code_exists(payload.ring_code):
        existing = repo.get_one(bird_id)
        if existing is None or existing.ring_code != payload.ring_code:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ring code already exists.")

    bird = repo.update(bird_id, payload)
    if bird is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bird not found or species does not exist.",
        )
    return bird


@router.delete("/{bird_id}", response_model=DeleteResponse, status_code=status.HTTP_200_OK)
def delete_bird(
    bird_id: int,
    repo: Annotated[BirdRepository, Depends(get_bird_repository)],
) -> DeleteResponse:
    """Delete a bird and cascade-delete its sightings."""
    deleted = repo.delete(bird_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bird not found.")
    return DeleteResponse(message="Bird deleted successfully.")
