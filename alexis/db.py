"""Database engine and session plumbing, shared by every module."""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from alexis.config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
# Session factory, not a constant: named in SQLAlchemy's conventional style.
SessionLocal = sessionmaker(  # pylint: disable=invalid-name
    bind=engine, expire_on_commit=False
)


class Base(DeclarativeBase):
    """Declarative base for all modules' models."""


def get_session() -> Iterator[Session]:
    """FastAPI dependency yielding a session that is always closed."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
