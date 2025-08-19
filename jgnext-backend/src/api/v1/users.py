"""
User CRUD endpoints for JGNEXT API (JWT required, i18n, consistent JSON).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from typing import List, Optional
from src.core.auth import get_current_user, hash_password
from src.core.i18n import translate as core_translate
from src.models.db import SessionLocal
from src.models.user import User
from src.services.user_service import criar_usuario
from sqlalchemy.orm import Session

router = APIRouter(prefix="/users", tags=["users"])

# Exemplo de tradução multilíngue
# Use centralized i18n: read Accept-Language header and pass to core.translate
def translate(key, request):
    lang = request.headers.get("Accept-Language")
    return core_translate(key, lang)

# Response helper
def json_response(status_code, message, data=None):
    return {"status": status_code, "message": message, "data": data}

@router.get("/", response_model=dict)
async def list_users(request: Request, user=Depends(get_current_user)):
    db: Session = SessionLocal()
    users = db.query(User).all()
    msg = translate("users.list.success", request)
    return json_response(200, msg, [u.to_dict() for u in users])


# also register the same handler for the path without trailing slash
@router.get("")
async def list_users_no_slash(request: Request, user=Depends(get_current_user)):
    return await list_users(request, user)

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_user(request: Request, user_data: dict):
    db: Session = SessionLocal()
    # Prefer central service which handles duplicate detection and hashing
    try:
        email = user_data.get("email")
        password = user_data.get("password")
        is_admin = bool(user_data.get("is_admin", False))
        new_user = criar_usuario(db, email, password, is_admin)
    except ValueError as e:
        msg = str(e)
        raise HTTPException(status_code=400, detail=msg)
    msg = translate("users.create.success", request)
    return json_response(201, msg, new_user.to_dict())


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user_no_slash(request: Request, user_data: dict):
    return await create_user(request, user_data)

@router.get("/{user_id}", response_model=dict)
async def get_user(request: Request, user_id: int, user=Depends(get_current_user)):
    db: Session = SessionLocal()
    found = db.query(User).filter(User.id == user_id).first()
    if not found:
        msg = translate("users.not_found", request)
        raise HTTPException(404, msg)
    msg = translate("users.get.success", request)
    return json_response(200, msg, found.to_dict())

@router.put("/{user_id}", response_model=dict)
async def update_user(request: Request, user_id: int, user_data: dict, user=Depends(get_current_user)):
    db: Session = SessionLocal()
    found = db.query(User).filter(User.id == user_id).first()
    if not found:
        msg = translate("users.not_found", request)
        raise HTTPException(404, msg)
    # Only allow updating specific fields; hash password if provided
    updatable = {"email", "is_active", "is_admin", "password", "name"}
    for k, v in user_data.items():
        if k not in updatable:
            continue
        if k == "password":
            setattr(found, "hashed_password", hash_password(v))
        else:
            setattr(found, k, v)
    db.commit()
    db.refresh(found)
    msg = translate("users.update.success", request)
    return json_response(200, msg, found.to_dict())

@router.delete("/{user_id}", response_model=dict)
async def delete_user(request: Request, user_id: int, user=Depends(get_current_user)):
    db: Session = SessionLocal()
    found = db.query(User).filter(User.id == user_id).first()
    if not found:
        msg = translate("users.not_found", request)
        raise HTTPException(404, msg)
    db.delete(found)
    db.commit()
    msg = translate("users.delete.success", request)
    return json_response(200, msg, found.to_dict())
