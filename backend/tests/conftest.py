"""
Pytest fixtures.

The test DB is a separate Postgres database (`pc_architect_ai_test`). It is
seeded once outside pytest (see Day 7 setup instructions). Each test runs
inside a transaction that is rolled back, so tests cannot leak state.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker


_DEV_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://pcai:pcai_dev_pw@localhost:5432/pc_architect_ai",
)
TEST_DB = os.environ.get(
    "TEST_DATABASE_URL",
    _DEV_URL.rsplit("/", 1)[0] + "/pc_architect_ai_test",
)


@pytest.fixture(scope="session")
def _engine():
    eng = create_engine(TEST_DB, pool_pre_ping=True, future=True)
    yield eng
    eng.dispose()


@pytest.fixture(scope="session", autouse=True)
def _require_seeded(_engine):
    """Exit early with a clear message if the test DB is empty."""
    try:
        with _engine.connect() as conn:
            n = conn.execute(text("SELECT COUNT(*) FROM products")).scalar()
    except Exception as exc:
        pytest.exit(
            f"Cannot query test DB ({TEST_DB}): {exc}\n"
            "Run the Day 7 setup: create the DB, alembic upgrade head, "
            "python scripts/seed_db.py against pc_architect_ai_test.",
            returncode=2,
        )
    if not n:
        pytest.exit(
            f"Test DB ({TEST_DB}) has 0 products. "
            "Seed it before running pytest.",
            returncode=2,
        )


@pytest.fixture
def db_session(_engine):
    connection = _engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(bind=connection, autoflush=False, autocommit=False, future=True)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    from app.main import app
    from app.db.deps import get_db

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
