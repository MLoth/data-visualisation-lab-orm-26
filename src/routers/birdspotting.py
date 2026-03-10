from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from common_models import DeleteResponse
from database import get_session
from models.birdspotting import BirdSpottingCreate, BirdSpottingUpdate, BirdSpottingWithBird
from repositories.birdspotting import BirdSpottingRepository

router = APIRouter(prefix="/birdspotting", tags=["Birdspotting"])


def get_birdspotting_repository(
    session: Annotated[Session, Depends(get_session)],
) -> BirdSpottingRepository:
    return BirdSpottingRepository(session)


@router.get("/", response_model=list[BirdSpottingWithBird], status_code=status.HTTP_200_OK)
def get_birdspottings(
    repo: Annotated[BirdSpottingRepository, Depends(get_birdspotting_repository)],
    observer_name: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[BirdSpottingWithBird]:
    """Return all observations with the linked bird."""
    return repo.get_all(observer_name=observer_name, offset=offset, limit=limit)


@router.get(
    "/{spotting_id}",
    response_model=BirdSpottingWithBird,
    status_code=status.HTTP_200_OK,
)
def get_birdspotting_by_id(
    spotting_id: int,
    repo: Annotated[BirdSpottingRepository, Depends(get_birdspotting_repository)],
) -> BirdSpottingWithBird:
    """Return one observation with its linked bird."""
    item = repo.get_one(spotting_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Birdspotting record not found.",
        )
    return item


@router.post("/", response_model=BirdSpottingWithBird, status_code=status.HTTP_201_CREATED)
def create_birdspotting(
    payload: BirdSpottingCreate,
    repo: Annotated[BirdSpottingRepository, Depends(get_birdspotting_repository)],
) -> BirdSpottingWithBird:
    """Create an observation for an existing bird."""
    item = repo.insert(payload)
    if item is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bird does not exist.")
    return item


@router.put(
    "/{spotting_id}",
    response_model=BirdSpottingWithBird,
    status_code=status.HTTP_200_OK,
)
def update_birdspotting(
    spotting_id: int,
    payload: BirdSpottingUpdate,
    repo: Annotated[BirdSpottingRepository, Depends(get_birdspotting_repository)],
) -> BirdSpottingWithBird:
    """Update an existing observation."""
    item = repo.update(spotting_id, payload)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Birdspotting record not found or bird does not exist.",
        )
    return item


@router.delete(
    "/{spotting_id}",
    response_model=DeleteResponse,
    status_code=status.HTTP_200_OK,
)
def delete_birdspotting(
    spotting_id: int,
    repo: Annotated[BirdSpottingRepository, Depends(get_birdspotting_repository)],
) -> DeleteResponse:
    """Delete an observation."""
    deleted = repo.delete(spotting_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Birdspotting record not found.",
        )
    return DeleteResponse(message="Birdspotting record deleted successfully.")
