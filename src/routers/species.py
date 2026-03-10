from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from common_models import DeleteResponse
from database import get_session
from models.birds import BirdPublic
from models.species import SpeciesCreate, SpeciesPublic, SpeciesUpdate, SpeciesWithBirds
from repositories.species import SpeciesRepository

router = APIRouter(prefix="/species", tags=["Species"])


def get_species_repository(
    session: Annotated[Session, Depends(get_session)],
) -> SpeciesRepository:
    return SpeciesRepository(session)


@router.get("/", response_model=list[SpeciesPublic], status_code=status.HTTP_200_OK)
def get_species(
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
    conservation_status: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[SpeciesPublic]:
    """Return every species stored in the database."""
    return repo.get_all(
        conservation_status=conservation_status,
        offset=offset,
        limit=limit,
    )


@router.get("/{species_id}", response_model=SpeciesWithBirds, status_code=status.HTTP_200_OK)
def get_species_by_id(
    species_id: int,
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
) -> SpeciesWithBirds:
    """Return one species together with its related birds."""
    species = repo.get_one(species_id)
    if species is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found.")
    return species


@router.get(
    "/{species_id}/birds",
    response_model=list[BirdPublic],
    status_code=status.HTTP_200_OK,
)
def get_birds_for_species(
    species_id: int,
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
) -> list[BirdPublic]:
    """Return all birds that belong to one species."""
    species = repo.get_one(species_id)
    if species is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found.")
    return species.birds


@router.post("/", response_model=SpeciesPublic, status_code=status.HTTP_201_CREATED)
def create_species(
    payload: SpeciesCreate,
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
) -> SpeciesPublic:
    """Create a new species."""
    return repo.insert(payload)


@router.put("/{species_id}", response_model=SpeciesPublic, status_code=status.HTTP_200_OK)
def update_species(
    species_id: int,
    payload: SpeciesUpdate,
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
) -> SpeciesPublic:
    """Update an existing species."""
    species = repo.update(species_id, payload)
    if species is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found.")
    return species


@router.delete("/{species_id}", response_model=DeleteResponse, status_code=status.HTTP_200_OK)
def delete_species(
    species_id: int,
    repo: Annotated[SpeciesRepository, Depends(get_species_repository)],
) -> DeleteResponse:
    """Delete a species when no birds still reference it."""
    try:
        deleted = repo.delete(species_id)
    except IntegrityError as exc:
        repo.session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Species cannot be deleted while birds still reference it.",
        ) from exc

    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found.")
    return DeleteResponse(message="Species deleted successfully.")
