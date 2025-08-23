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
    # Ensure model modules are imported so their tables are registered on Base
    try:
        from . import user  # noqa: F401
    except Exception:
        pass
    try:
        from . import activity  # noqa: F401
    except Exception:
        pass
    try:
        from . import apkmaster  # noqa: F401
    except Exception:
        pass
    try:
        from . import chat  # noqa: F401
    except Exception:
        pass
    try:
        from . import billing  # noqa: F401
    except Exception:
        pass
    try:
        from . import audit  # noqa: F401
    except Exception:
        pass
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        # best-effort during tests; let errors surface elsewhere if serious
        pass

# Auto-initialize DB in test environments to avoid race conditions with lifespan
try:
    if os.getenv("JGNEXT_ENV", "").lower() == "test" or os.getenv("FORCE_INIT_DB", "").lower() in ("1", "true", "yes"):
        init_db()
except Exception:
    pass
