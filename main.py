"""
FastAPI entrypoint for the AI Fitness Platform.

Run locally:
1) Create virtual env (optional):
   python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
2) Install dependencies:
   pip install -r requirements.txt
3) Start the API:
   uvicorn main:app --reload --port 8000
4) Open docs:
   http://localhost:8000/docs
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import Base, engine, get_db

# Import models before calling create_all so SQLAlchemy is aware of them.
# This avoids "no such table" errors when the app runs the first time.
from models import user as user_model  # noqa: F401
from models import history as history_model  # noqa: F401

from auth.auth_router import router as auth_router
from routes.analyze import router as analyze_router
from routes.workout import router as workout_router
from routes.meal import router as meal_router
from routes.health_tips import router as tips_router

# Create tables on startup (after models are imported)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Fitness Platform – AI Personal Trainer & Nutritionist",
    version="1.0.0",
)

# CORS configuration - use environment variable in production
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """
    Enhanced health check endpoint that verifies database and AI service status.
    """
    # Check database connection
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    # Check AI service configuration
    from services.ai_prompt import GEMINI_API_KEY
    ai_status = "configured" if GEMINI_API_KEY else "not_configured"
    
    overall_status = "healthy" if db_status == "connected" else "degraded"
    
    return {
        "status": overall_status,
        "database": db_status,
        "ai_service": ai_status,
        "version": "1.0.0"
    }


# Register routers
app.include_router(auth_router)
app.include_router(analyze_router)
app.include_router(workout_router)
app.include_router(meal_router)
app.include_router(tips_router)


