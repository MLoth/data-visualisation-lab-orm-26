from contextlib import asynccontextmanager

from fastapi import FastAPI

import models as _models  # Ensure response models rebuild after imports.
from database import start_db
from routers import birds_router, birdspotting_router, species_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    start_db()
    yield


app = FastAPI(
    title="Birds API",
    description="FastAPI assignment solution using PostgreSQL and SQLModel.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(species_router)
app.include_router(birds_router)
app.include_router(birdspotting_router)


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    """Basic health endpoint for quick startup checks."""
    return {"message": "Birds API is running."}
