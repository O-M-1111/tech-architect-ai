# Tech Architect AI

An intelligent PC building and consumer electronics recommendation
platform. Final-year B.E./B.Tech major project.

> **Honesty note:** this project is explicit about what is AI and what is not.
> The recommendation, compatibility, optimization, and bottleneck engines are
> **deterministic** — rule-based, weighted scoring, or constrained
> enumeration. The AI layer is the LLM assistant (optional) and the ML
> performance predictor (gated on real data).

## What's in the catalog

210 real products across 9 categories, with manufacturer specs and indicative
Indian prices (see `data/raw/README.md` for the scoring methodology):

- **PC components (84):** CPUs, GPUs, motherboards, RAM, storage, PSUs, cases, coolers
- **Laptops (15), Smartphones (21), Monitors (15)**
- **Keyboards (13), Mice (13)** — including Hall-effect boards and esports ultralights
- **Headphones (17), Speakers (16), TVs (16)**

Every category has a weighted-scoring advisor; the Setup Builder allocates a
budget across PC + monitor + keyboard + mouse + audio + TV and cross-checks
compatibility. Global catalog search, side-by-side comparison, upgrade
analysis, and a grounded assistant round out the toolset.

## Quick start (full stack via Docker)

```bash
cp .env.production.example .env.production
# edit .env.production: set POSTGRES_PASSWORD and JWT_SECRET_KEY
docker compose --env-file .env.production up -d --build
./scripts/demo_smoke.sh
```

## Quick start (local, no Docker)

```bash
# Backend (Python 3.11)
cd backend
py -3.11 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
# SQLite works for development; Postgres is the production target
export DATABASE_URL="sqlite:///$(pwd)/artifacts/dev.db"
.venv/Scripts/python -m alembic upgrade head
.venv/Scripts/python scripts/seed_db.py
.venv/Scripts/python -m uvicorn app.main:app --port 8000

# Frontend (separate terminal)
cd frontend
npm ci
npm run dev   # http://localhost:5173
```

## Tests

```bash
cd backend
export TEST_DATABASE_URL="$DATABASE_URL"   # seeded DB from the step above
.venv/Scripts/python -m pytest -q
```
