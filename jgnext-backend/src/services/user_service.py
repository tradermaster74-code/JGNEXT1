"""User service: create, authenticate, find by id.

Uses async SQLAlchemy sessions and JWT utilities.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session



def criar_usuario(db: Session, email: str, senha: str, is_admin: bool = False) -> User:
    # Check duplicate email
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing is not None:
        raise ValueError("Email já cadastrado")

    user = User(email=email, hashed_password=hash_password(senha), is_admin=is_admin)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Email já cadastrado")
    db.refresh(user)
    return user


def autenticar_usuario(db: Session, email: str, senha: str) -> TokenPair:
    result = db.execute(select(User).where(User.email == email, User.is_active == True))
    user = result.scalar_one_or_none()
    if not user or not verify_password(senha, user.hashed_password):
        raise ValueError("Credenciais inválidas")

    access = create_access_token(user.id, {"username": user.email, "is_admin": bool(user.is_admin)})
    # Opcional: também retornar refresh, se desejar o par completo
    return TokenPair(access_token=access, refresh_token="", token_type="bearer")


from src.core.auth import hash_password, verify_password, create_access_token, TokenPair
from src.models.user import User


def buscar_usuario_por_id(db: Session, user_id: int) -> Optional[User]:
    result = db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()
