"""
JWT authentication utilities for FastAPI.

Features:
- Password hashing with bcrypt
- Access and Refresh token creation (JWT)
- Token verification utilities
- get_current_user dependency to protect routes

Note: This is a simple in-memory demo. Replace the user store with your DB.
"""

from __future__ import annotations

import os
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel


# ===== Settings =====
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ===== Models =====
class User(BaseModel):
    id: int
    username: str
    is_admin: bool = False


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ===== Demo user store (replace with DB) =====
_USERS = {
    # username: (id, password_hash, is_admin)
    "admin": (1, pwd_context.hash("admin123"), True),
}

_REVOKED_JTIS: set[str] = set()


# ===== Password utils =====
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ===== JWT utils =====
def _expire_at(minutes: int = 15) -> datetime:
    return datetime.now(tz=timezone.utc) + timedelta(minutes=minutes)


def create_access_token(subject: str | int, extra: Optional[Dict[str, Any]] = None, expires_minutes: Optional[int] = None) -> str:
    expire_minutes = expires_minutes or ACCESS_TOKEN_EXPIRE_MINUTES
    to_encode: Dict[str, Any] = {"sub": str(subject), "type": "access", "exp": _expire_at(expire_minutes)}
    if extra:
        to_encode.update(extra)
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(subject: str | int, extra: Optional[Dict[str, Any]] = None, expires_days: Optional[int] = None) -> str:
    expire_days = expires_days or REFRESH_TOKEN_EXPIRE_DAYS
    to_encode: Dict[str, Any] = {"sub": str(subject), "type": "refresh", "exp": datetime.now(tz=timezone.utc) + timedelta(days=expire_days)}
    if extra:
        to_encode.update(extra)
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def verify_token(token: str, expected_type: Optional[str] = None) -> Dict[str, Any]:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        if payload.get("jti") in _REVOKED_JTIS:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revogado")
        if expected_type and payload.get("type") != expected_type:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tipo de token inválido")
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")


def login(username: str, password: str) -> TokenPair:
    user_tuple = _USERS.get(username)
    if not user_tuple or not verify_password(password, user_tuple[1]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
    user_id, _, is_admin = user_tuple
    access = create_access_token(user_id, {"username": username, "is_admin": is_admin})
    refresh = create_refresh_token(user_id, {"username": username})
    return TokenPair(access_token=access, refresh_token=refresh)


def refresh_token(refresh_token: str) -> TokenPair:
    payload = verify_token(refresh_token, expected_type="refresh")
    user_id = payload.get("sub")
    username = payload.get("username")
    # In a real app, re-check user status/roles here
    access = create_access_token(user_id, {"username": username})
    new_refresh = create_refresh_token(user_id, {"username": username})
    return TokenPair(access_token=access, refresh_token=new_refresh)


def logout(token: str) -> None:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        jti = payload.get("jti")
        if jti:
            _REVOKED_JTIS.add(jti)
    except JWTError:
        # ignore invalid token
        pass


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    payload = verify_token(token, expected_type="access")
    user_id = payload.get("sub")
    username = payload.get("username", "user")
    is_admin = bool(payload.get("is_admin", False))
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token sem usuário")
    return User(id=int(user_id), username=username, is_admin=is_admin)

