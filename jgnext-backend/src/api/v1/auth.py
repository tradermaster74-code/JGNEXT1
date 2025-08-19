from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from src.models.db import SessionLocal
from src.services.user_service import autenticar_usuario

router = APIRouter()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/login")
def login(payload: LoginRequest):
    db = SessionLocal()
    try:
        token_pair = autenticar_usuario(db, payload.email, payload.password)
        return {"access_token": token_pair.access_token, "token_type": token_pair.token_type}
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
