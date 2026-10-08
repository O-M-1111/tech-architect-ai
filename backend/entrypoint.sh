#!/usr/bin/env bash
set -euo pipefail

echo "== Tech Architect AI backend starting =="

python scripts/wait_for_db.py

echo "== Running Alembic migrations =="
alembic upgrade head

PRODUCTS_COUNT=$(
  python - <<PY
import os
from sqlalchemy import create_engine, text
url = os.environ["DATABASE_URL"]
engine = create_engine(url, pool_pre_ping=True, future=True)
try:
    with engine.connect() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM products")).scalar()
    print(int(n or 0))
except Exception:
    print(0)
PY
)

if [ "${PRODUCTS_COUNT:-0}" = "0" ]; then
  if [ "${SEED_ON_BOOT:-true}" = "true" ]; then
    echo "== Products table empty; running seed =="
    python scripts/seed_db.py || echo "Seed failed; continuing"
  fi
else
  echo "== Products table already has ${PRODUCTS_COUNT} rows; skipping seed =="
fi

echo "== Starting uvicorn =="
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*' --workers "${UVICORN_WORKERS:-2}"
