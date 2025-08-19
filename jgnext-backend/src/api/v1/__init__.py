from fastapi import APIRouter
from .routes_chat import router as chat_router
from src.api.routes import admin_insights

# include versioned v1 handlers implemented under src.api.v1
from . import users as users_v1
from . import activities as activities_v1
from . import insights as insights_v1
from . import auth as auth_v1

router = APIRouter()
router.include_router(chat_router, prefix="/chat", tags=["chat"])

# v1 resources implemented in this package
router.include_router(users_v1.router)
router.include_router(activities_v1.router)
router.include_router(insights_v1.router)
router.include_router(auth_v1.router)

router.include_router(admin_insights.router, tags=["admin"]) 
