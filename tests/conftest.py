"""Test fixtures"""

import pytest
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from src.infrastructure.database import Base, init_db, get_db
from src.main import create_app


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Create a test database session"""
    # Use in-memory SQLite database for testing
    init_db("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=__import__("src.infrastructure.database").infrastructure.database.engine)

    session_local = __import__("src.infrastructure.database").infrastructure.database.SessionLocal
    session = session_local()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=__import__("src.infrastructure.database").infrastructure.database.engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """Create a test client"""
    app = create_app()

    # Override database dependency
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    return TestClient(app)
