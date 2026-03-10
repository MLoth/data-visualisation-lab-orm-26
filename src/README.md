# Birds API

Reference solution for the birds assignment in `lab05-prep/assignment/assignment-birds.md`.

## Run locally

1. Create `.env` from `.env.example`.
2. Start PostgreSQL and Adminer:
   `docker compose -f compose.db.yaml up -d`
3. Create a virtual environment and install dependencies from `requirements.txt`.
4. Start the API:
   `fastapi dev main.py`

## Endpoints

- `GET /`
- `GET /species`
- `GET /species?conservation_status=Least%20Concern&offset=0&limit=10`
- `GET /species/{id}`
- `GET /species/{id}/birds`
- `POST /species`
- `PUT /species/{id}`
- `DELETE /species/{id}`
- `GET /birds`
- `GET /birds?species_id=1&offset=0&limit=10`
- `GET /birds/{id}`
- `POST /birds`
- `PUT /birds/{id}`
- `DELETE /birds/{id}`
- `GET /birdspotting`
- `GET /birdspotting?observer_name=Nina%20Peeters&offset=0&limit=10`
- `GET /birdspotting/{id}`
- `POST /birdspotting`
- `PUT /birdspotting/{id}`
- `DELETE /birdspotting/{id}`

## Extra tasks completed

- Full CRUD for species, birds, and birdspotting.
- Filtering on list endpoints by conservation status, species, and observer name.
- Back-reference support through `GET /species/{id}` and `GET /species/{id}/birds`.
- Non-negative age validation at both API and database level.
- Pagination on all list endpoints with `offset` and `limit`.
