import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (registers the tables)
from app.classification import ClassificationError
from app.database import Base, get_db
from app.main import app as fastapi_app
from app.main import get_classifier

TEST_DATABASE_URL = os.environ["DATABASE_URL"].rsplit("/", 1)[0] + "/civicflow_test"
assert TEST_DATABASE_URL.endswith("_test"), "Tests must only use the test database"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False)


def no_ai(_text: str) -> str:
    """Default fake: the AI is unavailable. Tests never call the real AI."""
    raise ClassificationError("AI disabled in tests")


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.create_all(engine)
    yield


@pytest.fixture(autouse=True)
def clean_tables():
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM enquiries"))
    yield


@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    fastapi_app.dependency_overrides[get_classifier] = lambda: no_ai
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def set_classifier():
    """Swap in a fake AI for one test."""

    def _set(fake):
        fastapi_app.dependency_overrides[get_classifier] = lambda: fake

    return _set
