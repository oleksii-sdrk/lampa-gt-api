# lampa-gt-api

FastAPI backend for **lampa-gt**, a platform for running custom GT7 racing tournaments. Organizers create tournaments with stages and race sessions, players join them, and the API keeps a catalog of cars, manufacturers and tracks in sync with the game.

> Work in progress. The API is used by a separate Next.js frontend.

## Features

- **Tournaments** with stages and race sessions; a tournament can be published only once it has a race
- **User profiles** with roles (admin / user) and avatars in object storage
- **GT7 catalog**: cars, manufacturers, tracks and track layouts (BoP, pit stop settings, time-at-start presets, rain availability)
- **Catalog and track sync with review**: the API fetches and parses official GT7 data, stages the differences against the database, and an admin approves or rejects each change. Images of approved cars and manufacturers are copied to the storage bucket
- **Daily car listings sync**: a scheduled job pulls car listings from an external source and validates the upstream data before writing it
- **Auth**: Supabase-issued access tokens are verified locally against the project's JWKS, without a network call to Supabase on every request

## Tech stack

- Python 3.14, FastAPI, Pydantic v2
- PostgreSQL, SQLAlchemy 2.0 (async, asyncpg), Alembic
- httpx for external APIs and the Supabase Storage REST API
- PyJWT for token verification
- pytest, mypy, ruff, uv
- Deployed on Vercel, with Vercel Schedules for scheduled jobs

## Project structure

Each domain lives in its own package under `app/` and follows the same layering:

```
app/
  tournaments/
    router.py       # HTTP layer: routes, request/response schemas, dependencies
    service.py      # business rules
    repository.py   # database access (SQLAlchemy)
    model.py        # ORM model
    schemas.py      # Pydantic schemas
    exceptions.py   # domain errors
    dependencies.py # wiring for FastAPI's dependency injection
  core/             # config, db session, shared models, storage client, error mapping
  auth/             # bearer token, current user, admin and profile checks, cron auth
  jobs/             # scheduled jobs (car listings sync)
  catalog_sync/, track_sync/, *_sync_changes/   # staging and review of upstream changes
  gt7_catalog/, gt7_tracklist/                  # fetching and parsing GT7 data
alembic/            # migrations
tests/              # parsers and sync logic
```

Domain errors are raised from services and mapped to HTTP status codes in one place (`app/core/http_errors.py`), so routers stay thin.

## Getting started

**Requirements:** Python 3.14, [uv](https://docs.astral.sh/uv/), a PostgreSQL database and a Supabase project (Auth and Storage). The Supabase project must sign tokens with an asymmetric key (Authentication > JWT Keys).

```bash
uv sync
cp .env.example .env          # fill in DATABASE_URL, SUPABASE_URL, CRON_SECRET, CORS_ORIGINS
uv run alembic upgrade head
uv run fastapi dev
```

Interactive API docs are served at `/docs`. With `DEBUG=true` the app also mounts `POST /dev/tokens`, which signs in against Supabase Auth and returns a token to paste into Swagger's Authorize dialog. Never enable it in production.

## Checks

```bash
uv run pytest
uv run ruff check .
uv run mypy app
```

## Deployment

The app runs on Vercel. `vercel.json` enables deployments for `main` and `dev` and schedules the car listings sync daily at 05:00 UTC (`/api/jobs/listings-sync`). The job endpoint requires `Authorization: Bearer <CRON_SECRET>`.

## TODOs

- Race results upload, processed asynchronously
- Weather conditions per stage session
- Periodic cleanup of orphaned images in storage

## Disclaimer

This is a fan project. It is not affiliated with or endorsed by Polyphony Digital or Sony Interactive Entertainment. Gran Turismo referred as GT7 is a trademark of Sony Interactive Entertainment Inc.
