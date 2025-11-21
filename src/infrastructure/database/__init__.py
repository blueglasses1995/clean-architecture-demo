"""Database configuration"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.pool import StaticPool

# Create base class for models
Base = declarative_base()

# Database engine and session (will be initialized by config)
engine = None
SessionLocal = None


def init_db(database_url: str, echo: bool = False) -> None:
    """Initialize database"""
    global engine, SessionLocal

    # Use StaticPool for SQLite in-memory database
    connect_args = {}
    poolclass = None

    if database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
        if ":memory:" in database_url:
            poolclass = StaticPool

    engine = create_engine(
        database_url,
        echo=echo,
        connect_args=connect_args,
        poolclass=poolclass,
    )

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables() -> None:
    """Create all tables"""
    Base.metadata.create_all(bind=engine)


def drop_tables() -> None:
    """Drop all tables"""
    Base.metadata.drop_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
