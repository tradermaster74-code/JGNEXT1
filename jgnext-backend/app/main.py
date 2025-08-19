"""
Main application entry point
"""
import uvicorn
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config.settings import get_settings
from app.routers import agent, chat, tools
from app.database.session import init_db

# Initialize FastAPI app
app = FastAPI(
    title="JGNEXT Enterprise Backend",
    description="API Backend for JGNEXT AI Platform",
    version="2.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(agent.router)
app.include_router(chat.router)
app.include_router(tools.router)

@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    settings = get_settings()
    print(f"Starting JGNEXT Backend v{settings.version} in {settings.environment} mode")
    init_db()

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to JGNEXT Enterprise Backend API"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

# For direct execution
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
