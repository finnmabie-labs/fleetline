# Fleetline

Shipment tracking for last-mile delivery. Three pieces live in this repo.

| Path | What it is |
|---|---|
| `api/` | FastAPI service. Shipments, status events, route optimization. Postgres for storage, Redis for read caching. |
| `web/` | Dispatcher dashboard. Static build, no runtime dependencies, served by nginx. |
| `cli/` | Tiny offline CLI for drivers' handhelds, shipped as a Python zipapp for each platform. |

## Running locally

```bash
cd api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
uvicorn fleetline.app:app --reload
```

Integration tests need `DATABASE_URL` and `REDIS_URL`. Without them they're skipped and the API uses an in-memory store.

```bash
cd web
npm ci && npm test && npm run build
```

## CI

GitHub Actions, in `.github/workflows/`.

- **CI** runs on every PR and on pushes to `main`. Lint, API tests across Python versions with Postgres and Redis, web build, multi-arch Docker images, and a deploy on `main`.
- **E2E** boots the API against Postgres and runs `scripts/smoke.sh` on every PR.
- **Release CLI** builds the CLI for Linux, macOS and Windows when a `v*` tag is pushed.
- **Nightly** runs perf regression, legacy Postgres compatibility and ETA model scoring.

Lately CI on a PR takes long enough that people context-switch while they wait, and the platform team has been asked to look at it.
