from __future__ import annotations

import os
import asyncio
from typing import AsyncGenerator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from src.api.main import app
from src.core.database import get_db
from src.models.db import Base
import src.models.user  # noqa: F401 - ensure model is registered with Base


TEST_DB_URL = "sqlite+aiosqlite:///./test_user.db"


async def _init_db(engine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def async_engine():
    # Ensure any previous test db is removed
    try:
        if os.path.exists("./test_user.db"):
            os.remove("./test_user.db")
    except Exception:
        pass

    engine = create_async_engine(TEST_DB_URL, future=True)
    await _init_db(engine)
    yield engine
    await engine.dispose()
    try:
        if os.path.exists("./test_user.db"):
            os.remove("./test_user.db")
    except Exception:
        pass


@pytest.fixture()
async def async_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    SessionLocal = async_sessionmaker(bind=async_engine, expire_on_commit=False, autoflush=False)
    async with SessionLocal() as session:
        yield session


@pytest.fixture()
def client(async_engine):
    # Override dependency to use our test DB
    SessionLocal = async_sessionmaker(bind=async_engine, expire_on_commit=False, autoflush=False)

    async def override_get_db():
        async with SessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_create_user(client: TestClient):
    payload = {"email": "user1@example.com", "password": "secret123"}
    r = client.post("/api/v1/users", json=payload)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["email"] == payload["email"]
    assert "id" in body


def test_login_valid(client: TestClient):
    # ensure user exists
    client.post("/api/v1/users", json={"email": "login@example.com", "password": "p@ssw0rd"})
    r = client.post("/api/v1/login", json={"email": "login@example.com", "password": "p@ssw0rd"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert "access_token" in body and body["access_token"]
    assert body.get("token_type") == "bearer"


def test_login_invalid(client: TestClient):
    # user exists with password ok; try wrong password
    client.post("/api/v1/users", json={"email": "badlogin@example.com", "password": "goodpass"})
    r = client.post("/api/v1/login", json={"email": "badlogin@example.com", "password": "wrong"})
    assert r.status_code == 401


def test_protected_without_token(client: TestClient):
    r = client.get("/api/v1/users/me")
    assert r.status_code in (401, 403)
