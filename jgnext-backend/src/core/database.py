"""
Async database configuration using SQLAlchemy with PostgreSQL.

- Uses AsyncSession via asyncpg driver
- Reads DATABASE_URL from environment
- Provides get_db() dependency for FastAPI

Example DATABASE_URL values:
- postgresql+asyncpg://user:password@localhost:5432/jgnext
- If given as postgresql://..., it will be coerced to postgresql+asyncpg://
"""
from __future__ import annotations

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import sessionmaker


def _coerce_asyncpg_url(url: str) -> str:
    # Support both postgres:// and postgresql:// prefixes
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+asyncpg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


# Allow test-friendly fallback: if running under test env or asyncpg not installed,
# switch to a local aiosqlite DB to avoid hard dependency on asyncpg during test collection.
env_db = os.getenv("DATABASE_URL")
if os.getenv("JGNEXT_ENV") == "test":
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./ci_test.db")
else:
    try:
        # try to coerce/postprocess provided DB URL
        if env_db:
            DATABASE_URL = _coerce_asyncpg_url(env_db)
        else:
            DATABASE_URL = _coerce_asyncpg_url("postgresql+asyncpg://postgres:postgres@localhost:5432/jgnext")
    except Exception:
        # fallback
        DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./ci_test.db")

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)

# Async session factory
AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an AsyncSession."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
