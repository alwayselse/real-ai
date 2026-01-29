"""
Database session management with PostgreSQL support.

This module creates the SQLAlchemy engine and session factory.
Supports both PostgreSQL (production) and SQLite (fallback).
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import settings


def get_engine():
    """
    Create SQLAlchemy engine with database-specific configuration.
    
    PostgreSQL: Uses connection pooling for performance
    SQLite: Uses check_same_thread=False for FastAPI compatibility
    """
    
    # Detect database type from connection string
    is_sqlite = settings.DATABASE_URL.startswith("sqlite")
    
    if is_sqlite:
        # SQLite configuration
        engine = create_engine(
            settings.DATABASE_URL,
            connect_args={"check_same_thread": False},  # Required for FastAPI
            poolclass=NullPool,  # SQLite doesn't need connection pooling
            echo=settings.DB_ECHO,
        )
    else:
        # PostgreSQL configuration with connection pooling
        engine = create_engine(
            settings.DATABASE_URL,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_timeout=settings.DB_POOL_TIMEOUT,
            pool_pre_ping=True,  # Verify connections before using
            echo=settings.DB_ECHO,
            poolclass=QueuePool,
        )
    
    return engine


# Create engine instance
engine = get_engine()


# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db():
    """
    Dependency function for FastAPI routes.
    
    Usage:
        @app.get("/")
        def read_root(db: Session = Depends(get_db)):
            # use db here
            pass
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
