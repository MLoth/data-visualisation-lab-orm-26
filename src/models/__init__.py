from models.birds import Bird, BirdCreate, BirdPublic, BirdUpdate, BirdWithSightings, BirdWithSpecies
from models.birdspotting import (
    BirdSpotting,
    BirdSpottingCreate,
    BirdSpottingPublic,
    BirdSpottingUpdate,
    BirdSpottingWithBird,
)
from models.species import Species, SpeciesCreate, SpeciesPublic, SpeciesUpdate, SpeciesWithBirds

SpeciesWithBirds.model_rebuild(_types_namespace={"BirdPublic": BirdPublic})
BirdWithSpecies.model_rebuild(_types_namespace={"SpeciesPublic": SpeciesPublic})
BirdWithSightings.model_rebuild(_types_namespace={"BirdSpottingPublic": BirdSpottingPublic})
BirdSpottingWithBird.model_rebuild(_types_namespace={"BirdPublic": BirdPublic})
