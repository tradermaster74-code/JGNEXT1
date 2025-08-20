from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from src.models.db import SessionLocal
from src.services.user_service import autenticar_usuario
from fastapi import Body

router = APIRouter()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/login")
def login(payload: LoginRequest):
    db = SessionLocal()
    try:
        token_pair = autenticar_usuario(db, payload.email, payload.password)
        # Return both access and refresh tokens; clients can store refresh token in a secure cookie if desired
        return {"access_token": token_pair.access_token, "refresh_token": token_pair.refresh_token, "token_type": token_pair.token_type}
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/refresh")
def refresh_token_endpoint(payload: RefreshRequest):
    """Rotate/refresh tokens: prefer src.core.security.rotate_refresh_token when available.

    Request body: {"refresh_token": "..."}
    Returns: {access_token, refresh_token, token_type}
    """
    token = payload.refresh_token
    if not token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token ausente")

    # Try to use the new security module first (rotation + storage)
    try:
        from src.core.security import rotate_refresh_token, verify_refresh_token, create_access_token as security_create_access
    except Exception:
        rotate_refresh_token = None

    if rotate_refresh_token:
        # verify old token and rotate
        verified = None
        try:
            verified = verify_refresh_token(token)
        except Exception:
            verified = None
        if not verified:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido")
        new_refresh = rotate_refresh_token(token)
        if not new_refresh:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Falha ao rotacionar refresh token")
        user_id = int(verified.get("sub"))
        access = security_create_access(user_id)
        return {"access_token": access, "refresh_token": new_refresh, "token_type": "bearer"}

    # Fallback to existing auth utility which returns a TokenPair
    try:
        from src.core.auth import refresh_token as auth_refresh
        pair = auth_refresh(token)
        return {"access_token": pair.access_token, "refresh_token": pair.refresh_token, "token_type": pair.token_type}
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido")


@router.post("/logout")
def logout_endpoint(payload: RefreshRequest = Body(...)):
    token = payload.refresh_token
    if not token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token ausente")

    try:
        from src.core.security import revoke_refresh_token
        ok = revoke_refresh_token(token)
        if ok:
            return {"status": "ok", "message": "Logout efetuado"}
    except Exception:
        pass

    # fallback: try to use auth.logout which marks jti revoked in memory
    try:
        from src.core.auth import logout as auth_logout
        auth_logout(token)
        return {"status": "ok", "message": "Logout efetuado"}
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Falha ao efetuar logout")
