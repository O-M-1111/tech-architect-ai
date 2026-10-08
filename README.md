# Tech Architect AI

An AI-powered intelligent PC building and consumer electronics recommendation
platform. Final-year B.E./B.Tech major project.

> **Honesty note:** this project is explicit about what is AI and what is not.
> The recommendation, compatibility, optimization, and bottleneck engines are
> **deterministic** â€” rule-based, weighted scoring, or constrained
> enumeration. The AI layer is the LLM assistant (optional) and the ML
> performance predictor (gated on real data).

## Quick start (full stack via Docker)

```bash
cp .env.production.example .env.production
# edit .env.production: set POSTGRES_PASSWORD and JWT_SECRET_KEY
docker compose --env-file .env.production up -d --build
./scripts/demo_smoke.sh