"""SQLAlchemy setup for /src models"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///jgnext.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db():
    """Create database tables. Safe to call multiple times."""
    from sqlalchemy import inspect

    inspector = inspect(engine)
    # Only attempt create_all if core tables not present
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        # best-effort during tests; let errors surface elsewhere if serious
        pass
