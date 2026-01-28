from typing import Generator

from app.db.session import SessionLocal


def get_db() -> Generator:
    """
    FastAPI dependency that provides a database session
    and guarantees cleanup after request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
