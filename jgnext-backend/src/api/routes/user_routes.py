from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from src.models.db import SessionLocal
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.auth import get_current_user, User as AuthUser
from src.services.user_service import (
    criar_usuario,
    autenticar_usuario,
    buscar_usuario_por_id,
)

router = APIRouter()


class UserCreate(BaseModel):
    email: EmailStr
    password: Optional[str] = None
    hashed_password: Optional[str] = None
    is_admin: bool = False


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Response helper to match v1 format
def json_response(status_code: int, message: str, data=None):
    return {"status": status_code, "message": message, "data": data}


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate) -> Dict[str, Any]:
    db: Session = SessionLocal()
    try:
        # criar_usuario accepts either a raw password (senha) or a pre-hashed password
        user = criar_usuario(db, payload.email, senha=payload.password, hashed_password=payload.hashed_password, is_admin=payload.is_admin)
        msg = "Usuário criado com sucesso"
        return json_response(201, msg, {"id": user.id, "email": user.email, "is_admin": user.is_admin})
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/users", status_code=status.HTTP_200_OK)
def list_users() -> Dict[str, Any]:
    db: Session = SessionLocal()
    users = db.query("users").all()
    # Fall back: return minimal user list
    try:
        from src.models.user import User
        users_objs = db.query(User).all()
        items = [{"id": u.id, "email": u.email, "is_admin": u.is_admin} for u in users_objs]
    except Exception:
        items = []
    msg = "Usuários listados com sucesso"
    return json_response(200, msg, items)


@router.post("/login")
def login(payload: LoginRequest) -> Dict[str, Any]:
    db: Session = SessionLocal()
    try:
        token_pair = autenticar_usuario(db, payload.email, payload.password)
        return {"access_token": token_pair.access_token, "token_type": token_pair.token_type}
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")


@router.get("/users/me")
def get_me(auth_user: AuthUser = Depends(get_current_user)) -> Dict[str, Any]:
    db: Session = SessionLocal()
    user = buscar_usuario_por_id(db, auth_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado")
    return {"id": user.id, "email": user.email, "is_admin": user.is_admin, "is_active": user.is_active}
