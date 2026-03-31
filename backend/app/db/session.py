from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.settings import settings


def _normalize_sqlite_url(url: str) -> str:
    # Allow "sqlite:///./file" (relative) and "sqlite:////abs/path"
    return url


engine = create_engine(
    _normalize_sqlite_url(settings.database_url),
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def get_db() -> Session:
    db = SessionLocal()
    try:
        return db
    finally:
        # Caller is expected to close. This helper is used for non-dependency contexts.
        pass


def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

